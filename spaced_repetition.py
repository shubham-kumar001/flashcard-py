from datetime import datetime, timedelta
from enum import Enum
from typing import Tuple
from .models import Flashcard

class ReviewQuality(Enum):
    """Quality ratings for spaced repetition (SM2 algorithm)."""
    AGAIN = 0  # Complete blackout
    HARD = 1   # Incorrect response; remembered with difficulty
    GOOD = 2   # Correct response with some difficulty
    EASY = 3   # Perfect response

class SpacedRepetitionSystem:
    """Implements the SM2 spaced repetition algorithm."""
    
    @staticmethod
    def calculate_next_review(card: Flashcard, quality: ReviewQuality) -> Tuple[Flashcard, timedelta]:
        """
        Update card's spaced repetition parameters based on review quality.
        Returns updated card and next interval in days.
        """
        if quality == ReviewQuality.AGAIN:
            card.interval = 1
            card.repetitions = 0
        else:
            if card.repetitions == 0:
                card.interval = 1
            elif card.repetitions == 1:
                card.interval = 6
            else:
                # SM2 algorithm formula
                card.interval = int(card.interval * card.ease_factor)
            
            # Update ease factor
            card.ease_factor += (0.1 - (5 - quality.value) * (0.08 + (5 - quality.value) * 0.02))
            card.ease_factor = max(1.3, card.ease_factor)  # Minimum ease factor
        
        if quality.value >= ReviewQuality.GOOD.value:
            card.repetitions += 1
        
        # Calculate next review date
        next_review_date = datetime.now() + timedelta(days=card.interval)
        card.next_review = next_review_date
        
        return card, timedelta(days=card.interval)
    
    @staticmethod
    def get_initial_interval(quality: ReviewQuality) -> int:
        """Get initial interval based on first review quality."""
        intervals = {
            ReviewQuality.AGAIN: 1,
            ReviewQuality.HARD: 1,
            ReviewQuality.GOOD: 3,
            ReviewQuality.EASY: 4
        }
        return intervals.get(quality, 1)