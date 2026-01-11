from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional, List
import uuid

@dataclass
class Flashcard:
    """Represents a single flashcard with question and answer."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    question: str = ""
    answer: str = ""
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    # Spaced repetition fields
    interval: int = 1  # Days until next review
    ease_factor: float = 2.5  # How easy the card is (SM2 algorithm)
    repetitions: int = 0  # Number of times reviewed
    next_review: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """Convert flashcard to dictionary for serialization."""
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'interval': self.interval,
            'ease_factor': self.ease_factor,
            'repetitions': self.repetitions,
            'next_review': self.next_review.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Flashcard':
        """Create flashcard from dictionary."""
        card = cls(
            id=data.get('id', str(uuid.uuid4())[:8]),
            question=data['question'],
            answer=data['answer'],
            tags=data.get('tags', []),
        )
        
        # Parse datetime fields
        if 'created_at' in data:
            card.created_at = datetime.fromisoformat(data['created_at'])
        if 'next_review' in data:
            card.next_review = datetime.fromisoformat(data['next_review'])
        
        # Spaced repetition fields
        card.interval = data.get('interval', 1)
        card.ease_factor = data.get('ease_factor', 2.5)
        card.repetitions = data.get('repetitions', 0)
        
        return card
    
    def __str__(self) -> str:
        return f"Card[{self.id}]: {self.question[:50]}..."

@dataclass
class Deck:
    """Collection of flashcards with metadata."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    description: str = ""
    flashcards: List[Flashcard] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_flashcard(self, question: str, answer: str, tags: List[str] = None) -> Flashcard:
        """Add a new flashcard to the deck."""
        card = Flashcard(question=question, answer=answer, tags=tags or [])
        self.flashcards.append(card)
        return card
    
    def remove_flashcard(self, card_id: str) -> bool:
        """Remove a flashcard by ID."""
        for i, card in enumerate(self.flashcards):
            if card.id == card_id:
                self.flashcards.pop(i)
                return True
        return False
    
    def get_flashcard(self, card_id: str) -> Optional[Flashcard]:
        """Get a flashcard by ID."""
        for card in self.flashcards:
            if card.id == card_id:
                return card
        return None
    
    def get_cards_for_review(self) -> List[Flashcard]:
        """Get cards that are due for review."""
        now = datetime.now()
        return [card for card in self.flashcards if card.next_review <= now]
    
    def to_dict(self) -> dict:
        """Convert deck to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'flashcards': [card.to_dict() for card in self.flashcards]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Deck':
        """Create deck from dictionary."""
        deck = cls(
            id=data.get('id', str(uuid.uuid4())[:8]),
            name=data['name'],
            description=data.get('description', ''),
            tags=data.get('tags', [])
        )
        
        if 'created_at' in data:
            deck.created_at = datetime.fromisoformat(data['created_at'])
        
        # Load flashcards
        if 'flashcards' in data:
            for card_data in data['flashcards']:
                deck.flashcards.append(Flashcard.from_dict(card_data))
        
        return deck
    
    def __str__(self) -> str:
        return f"Deck[{self.id}]: {self.name} ({len(self.flashcards)} cards)"