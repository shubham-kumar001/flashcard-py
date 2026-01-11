import unittest
from datetime import datetime, timedelta
from src.models import Deck, Flashcard
from src.study_session import StudySession, StudyMode
from src.spaced_repetition import ReviewQuality

class TestStudySession(unittest.TestCase):
    def setUp(self):
        self.deck = Deck(name="Test Deck")
        # Add some test cards
        self.card1 = self.deck.add_flashcard("Q1", "A1", ["tag1"])
        self.card2 = self.deck.add_flashcard("Q2", "A2", ["tag2"])
        self.card3 = self.deck.add_flashcard("Q3", "A3", ["tag1"])
        
        # Set different review dates
        self.card1.next_review = datetime.now() - timedelta(days=1)  # Due
        self.card2.next_review = datetime.now() + timedelta(days=1)  # Not due
        self.card3.next_review = datetime.now() - timedelta(days=1)  # Due
    
    def test_review_mode(self):
        session = StudySession(self.deck, StudyMode.REVIEW)
        self.assertEqual(len(session.session_cards), 2)  # Only card1 and card3 are due
        self.assertIn(self.card1, session.session_cards)
        self.assertIn(self.card3, session.session_cards)
    
    def test_all_mode(self):
        session = StudySession(self.deck, StudyMode.ALL)
        self.assertEqual(len(session.session_cards), 3)  # All cards
    
    def test_tag_mode(self):
        session = StudySession(self.deck, StudyMode.TAG, "tag1")
        self.assertEqual(len(session.session_cards), 2)  # card1 and card3
        self.assertIn(self.card1, session.session_cards)
        self.assertIn(self.card3, session.session_cards)
        self.assertNotIn(self.card2, session.session_cards)
    
    def test_new_mode(self):
        # All cards are new initially
        session = StudySession(self.deck, StudyMode.NEW)
        self.assertEqual(len(session.session_cards), 3)
        
        # Mark one card as reviewed
        self.card1.repetitions = 1
        session = StudySession(self.deck, StudyMode.NEW)
        self.assertEqual(len(session.session_cards), 2)  # Only card2 and card3 are new
    
    def test_has_next_card(self):
        session = StudySession(self.deck, StudyMode.REVIEW)
        self.assertTrue(session.has_next_card())
        
        # Simulate reviewing all cards
        while session.has_next_card():
            card = session.get_current_card()
            session.submit_review(ReviewQuality.GOOD)
        
        self.assertFalse(session.has_next_card())
    
    def test_get_progress(self):
        session = StudySession(self.deck, StudyMode.REVIEW)
        reviewed, total, percentage = session.get_progress()
        self.assertEqual(reviewed, 0)
        self.assertEqual(total, 2)
        self.assertEqual(percentage, 0)
        
        # Review one card
        session.submit_review(ReviewQuality.GOOD)
        reviewed, total, percentage = session.get_progress()
        self.assertEqual(reviewed, 1)
        self.assertEqual(total, 2)
        self.assertEqual(percentage, 50)
    
    def test_get_stats(self):
        session = StudySession(self.deck, StudyMode.REVIEW)
        
        # Review two cards
        session.submit_review(ReviewQuality.GOOD)
        session.submit_review(ReviewQuality.EASY)
        
        stats = session.get_stats()
        self.assertEqual(stats['cards_reviewed'], 2)
        self.assertEqual(stats['cards_correct'], 2)
        self.assertEqual(stats['accuracy'], 100)
        self.assertIn('duration_seconds', stats)
        self.assertIn('cards_per_minute', stats)
    
    def test_skip_card(self):
        session = StudySession(self.deck, StudyMode.REVIEW)
        initial_count = len(session.session_cards)
        
        self.assertTrue(session.skip_card())
        self.assertEqual(session.current_card_index, 1)
        
        # Skip all remaining cards
        while session.has_next_card():
            session.skip_card()
        
        self.assertFalse(session.has_next_card())

if __name__ == '__main__':
    unittest.main()