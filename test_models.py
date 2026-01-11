import unittest
from datetime import datetime
from src.models import Flashcard, Deck

class TestFlashcard(unittest.TestCase):
    def test_flashcard_creation(self):
        card = Flashcard(question="What is Python?", answer="A programming language")
        self.assertEqual(card.question, "What is Python?")
        self.assertEqual(card.answer, "A programming language")
        self.assertEqual(card.repetitions, 0)
        self.assertEqual(card.interval, 1)
    
    def test_flashcard_to_dict(self):
        card = Flashcard(question="Test", answer="Answer", tags=["test", "python"])
        card_dict = card.to_dict()
        
        self.assertEqual(card_dict['question'], "Test")
        self.assertEqual(card_dict['answer'], "Answer")
        self.assertEqual(card_dict['tags'], ["test", "python"])
        self.assertIn('id', card_dict)
    
    def test_flashcard_from_dict(self):
        data = {
            'question': 'Test',
            'answer': 'Answer',
            'tags': ['test'],
            'interval': 5,
            'repetitions': 3
        }
        card = Flashcard.from_dict(data)
        
        self.assertEqual(card.question, "Test")
        self.assertEqual(card.answer, "Answer")
        self.assertEqual(card.tags, ["test"])
        self.assertEqual(card.interval, 5)
        self.assertEqual(card.repetitions, 3)

class TestDeck(unittest.TestCase):
    def test_deck_creation(self):
        deck = Deck(name="Python Deck", description="Test deck")
        self.assertEqual(deck.name, "Python Deck")
        self.assertEqual(deck.description, "Test deck")
        self.assertEqual(len(deck.flashcards), 0)
    
    def test_add_flashcard(self):
        deck = Deck(name="Test")
        card = deck.add_flashcard("Q1", "A1", ["test"])
        
        self.assertEqual(len(deck.flashcards), 1)
        self.assertEqual(deck.flashcards[0].question, "Q1")
        self.assertEqual(deck.flashcards[0].answer, "A1")
        self.assertEqual(deck.flashcards[0].tags, ["test"])
    
    def test_remove_flashcard(self):
        deck = Deck(name="Test")
        card = deck.add_flashcard("Q1", "A1")
        
        self.assertTrue(deck.remove_flashcard(card.id))
        self.assertEqual(len(deck.flashcards), 0)
        self.assertFalse(deck.remove_flashcard("nonexistent"))
    
    def test_get_cards_for_review(self):
        deck = Deck(name="Test")
        card1 = deck.add_flashcard("Q1", "A1")
        card2 = deck.add_flashcard("Q2", "A2")
        
        # Set one card for review now, one for future
        card1.next_review = datetime.now()
        card2.next_review = datetime(2100, 1, 1)  # Far future
        
        due_cards = deck.get_cards_for_review()
        self.assertEqual(len(due_cards), 1)
        self.assertEqual(due_cards[0].id, card1.id)

if __name__ == '__main__':
    unittest.main()