from typing import List, Optional, Dict
from .models import Deck, Flashcard

class DeckManager:
    """Manages multiple flashcard decks."""
    
    def __init__(self):
        self.decks: Dict[str, Deck] = {}
    
    def create_deck(self, name: str, description: str = "", tags: List[str] = None) -> Deck:
        """Create a new deck."""
        deck = Deck(name=name, description=description, tags=tags or [])
        self.decks[deck.id] = deck
        return deck
    
    def get_deck(self, deck_id: str) -> Optional[Deck]:
        """Get a deck by ID."""
        return self.decks.get(deck_id)
    
    def get_deck_by_name(self, name: str) -> Optional[Deck]:
        """Get a deck by name."""
        for deck in self.decks.values():
            if deck.name.lower() == name.lower():
                return deck
        return None
    
    def delete_deck(self, deck_id: str) -> bool:
        """Delete a deck by ID."""
        if deck_id in self.decks:
            del self.decks[deck_id]
            return True
        return False
    
    def list_decks(self) -> List[Deck]:
        """Get all decks."""
        return list(self.decks.values())
    
    def search_cards(self, query: str, tag: str = None) -> List[Flashcard]:
        """Search for cards across all decks."""
        results = []
        for deck in self.decks.values():
            for card in deck.flashcards:
                if (query.lower() in card.question.lower() or 
                    query.lower() in card.answer.lower()):
                    if tag is None or tag in card.tags:
                        results.append((deck, card))
        return results
    
    def get_stats(self) -> Dict:
        """Get statistics about all decks."""
        total_cards = 0
        cards_for_review = 0
        total_decks = len(self.decks)
        
        for deck in self.decks.values():
            total_cards += len(deck.flashcards)
            cards_for_review += len(deck.get_cards_for_review())
        
        return {
            'total_decks': total_decks,
            'total_cards': total_cards,
            'cards_for_review': cards_for_review,
            'decks': [
                {
                    'name': deck.name,
                    'cards': len(deck.flashcards),
                    'due': len(deck.get_cards_for_review())
                }
                for deck in self.decks.values()
            ]
        }