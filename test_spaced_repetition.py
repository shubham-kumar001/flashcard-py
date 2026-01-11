import unittest
from datetime import datetime, timedelta
from src.models import Flashcard
from src.spaced_repetition import SpacedRepetitionSystem, ReviewQuality

class TestSpacedRepetitionSystem(unittest.TestCase):
    def setUp(self):
        self.card = Flashcard(question="Test", answer="Answer")
        self.srs = SpacedRepetitionSystem()
    
    def test_initial_interval(self):
        self.assertEqual(self.srs.get_initial_interval(ReviewQuality.AGAIN), 1)
        self.assertEqual(self.srs.get_initial_interval(ReviewQuality.HARD), 1)
        self.assertEqual(self.srs.get_initial_interval(ReviewQuality.GOOD), 3)
        self.assertEqual(self.srs.get_initial_interval(ReviewQuality.EASY), 4)
    
    def test_calculate_again_quality(self):
        card, interval = self.srs.calculate_next_review(self.card, ReviewQuality.AGAIN)
        self.assertEqual(card.interval, 1)
        self.assertEqual(card.repetitions, 0)
        self.assertEqual(interval.days, 1)
    
    def test_calculate_good_quality_first_review(self):
        self.card.repetitions = 0
        card, interval = self.srs.calculate_next_review(self.card, ReviewQuality.GOOD)
        self.assertEqual(card.interval, 1)
        self.assertEqual(card.repetitions, 1)
        self.assertEqual(interval.days, 1)
    
    def test_calculate_easy_quality_second_review(self):
        self.card.repetitions = 1
        self.card.interval = 1
        self.card.ease_factor = 2.5
        card, interval = self.srs.calculate_next_review(self.card, ReviewQuality.EASY)
        self.assertEqual(card.repetitions, 2)
        self.assertTrue(card.interval > 1)
    
    def test_ease_factor_minimum(self):
        # Test that ease factor doesn't go below 1.3
        self.card.ease_factor = 1.3
        card, _ = self.srs.calculate_next_review(self.card, ReviewQuality.AGAIN)
        self.assertEqual(card.ease_factor, 1.3)
    
    def test_next_review_date(self):
        card, interval = self.srs.calculate_next_review(self.card, ReviewQuality.GOOD)
        expected_date = datetime.now() + timedelta(days=card.interval)
        # Allow for slight time differences
        time_diff = abs((card.next_review - expected_date).total_seconds())
        self.assertLess(time_diff, 1)  # Less than 1 second difference

if __name__ == '__main__':
    unittest.main()