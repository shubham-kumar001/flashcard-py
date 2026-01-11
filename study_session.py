from typing import List, Tuple, Optional
from datetime import datetime
from enum import Enum
from .models import Deck, Flashcard
from .spaced_repetition import SpacedRepetitionSystem, ReviewQuality

class StudyMode(Enum):
    """Different study modes."""
    REVIEW = "review"  # Only cards due for review
    NEW = "new"        # Only new cards
    ALL = "all"        # All cards
    TAG = "tag"        # Cards with specific tag

class StudySession:
    """Manages a study session with various modes."""
    
    def __init__(self, deck: Deck, mode: StudyMode = StudyMode.REVIEW, tag: str = None):
        self.deck = deck
        self.mode = mode
        self.tag = tag
        self.current_card_index = 0
        self.cards_reviewed = 0
        self.cards_correct = 0
        self.start_time = datetime.now()
        self.session_cards = self._get_session_cards()
    
    def _get_session_cards(self) -> List[Flashcard]:
        """Get cards for the current study session based on mode."""
        if self.mode == StudyMode.REVIEW:
            cards = self.deck.get_cards_for_review()
        elif self.mode == StudyMode.NEW:
            # New cards are those with repetitions = 0
            cards = [card for card in self.deck.flashcards if card.repetitions == 0]
        elif self.mode == StudyMode.TAG and self.tag:
            cards = [card for card in self.deck.flashcards if self.tag in card.tags]
        else:  # StudyMode.ALL
            cards = self.deck.flashcards.copy()
        
        # Shuffle cards for study
        import random
        random.shuffle(cards)
        return cards
    
    def has_next_card(self) -> bool:
        """Check if there are more cards to study."""
        return self.current_card_index < len(self.session_cards)
    
    def get_current_card(self) -> Optional[Flashcard]:
        """Get the current card."""
        if not self.has_next_card():
            return None
        return self.session_cards[self.current_card_index]
    
    def submit_review(self, quality: ReviewQuality) -> Tuple[Flashcard, int]:
        """
        Submit review for current card and move to next.
        Returns (updated_card, next_interval_days)
        """
        if not self.has_next_card():
            raise ValueError("No cards left to review")
        
        current_card = self.get_current_card()
        updated_card, interval = SpacedRepetitionSystem.calculate_next_review(current_card, quality)
        
        self.cards_reviewed += 1
        if quality.value >= ReviewQuality.GOOD.value:
            self.cards_correct += 1
        
        # Update card in deck
        deck_card = self.deck.get_flashcard(current_card.id)
        if deck_card:
            deck_card.interval = updated_card.interval
            deck_card.ease_factor = updated_card.ease_factor
            deck_card.repetitions = updated_card.repetitions
            deck_card.next_review = updated_card.next_review
        
        self.current_card_index += 1
        return updated_card, interval.days
    
    def skip_card(self) -> bool:
        """Skip current card without reviewing."""
        if self.has_next_card():
            self.current_card_index += 1
            return True
        return False
    
    def get_progress(self) -> Tuple[int, int, float]:
        """Get session progress: (reviewed, total, percentage)."""
        total = len(self.session_cards)
        reviewed = self.current_card_index
        percentage = (reviewed / total * 100) if total > 0 else 0
        return reviewed, total, percentage
    
    def get_stats(self) -> dict:
        """Get session statistics."""
        duration = datetime.now() - self.start_time
        accuracy = (self.cards_correct / self.cards_reviewed * 100) if self.cards_reviewed > 0 else 0
        
        return {
            'cards_reviewed': self.cards_reviewed,
            'cards_correct': self.cards_correct,
            'accuracy': round(accuracy, 1),
            'duration_seconds': duration.total_seconds(),
            'cards_per_minute': (self.cards_reviewed / duration.total_seconds() * 60) if duration.total_seconds() > 0 else 0
        }