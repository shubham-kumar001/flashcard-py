"""
Flashcard Study System Package
A professional flashcard application with spaced repetition algorithm.
"""

__version__ = "1.0.0"
__author__ = "Flashcard Team"
__description__ = "Professional flashcard application with spaced repetition"

# Make key classes available at package level
from .models import Flashcard, Deck
from .deck_manager import DeckManager
from .study_session import StudySession, StudyMode
from .spaced_repetition import SpacedRepetitionSystem, ReviewQuality
from .file_handler import FileHandler

__all__ = [
    'Flashcard',
    'Deck',
    'DeckManager',
    'StudySession',
    'StudyMode',
    'SpacedRepetitionSystem',
    'ReviewQuality',
    'FileHandler'
]