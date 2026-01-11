import json
import os
from typing import List, Optional
from .models import Deck
from .deck_manager import DeckManager

class FileHandler:
    """Handles saving and loading decks from files."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def save_deck(self, deck: Deck, filename: str = None) -> str:
        """Save a single deck to a JSON file."""
        if filename is None:
            filename = f"{deck.name.lower().replace(' ', '_')}.json"
        
        filepath = os.path.join(self.data_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(deck.to_dict(), f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def load_deck(self, filepath: str) -> Optional[Deck]:
        """Load a deck from a JSON file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return Deck.from_dict(data)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading deck from {filepath}: {e}")
            return None
    
    def save_all_decks(self, deck_manager: DeckManager, filename: str = "decks.json") -> str:
        """Save all decks to a single JSON file."""
        filepath = os.path.join(self.data_dir, filename)
        
        data = {
            'version': '1.0',
            'saved_at': datetime.now().isoformat(),
            'decks': [deck.to_dict() for deck in deck_manager.list_decks()]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def load_all_decks(self, deck_manager: DeckManager, filename: str = "decks.json") -> int:
        """Load all decks from a JSON file."""
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            loaded_count = 0
            for deck_data in data.get('decks', []):
                deck = Deck.from_dict(deck_data)
                deck_manager.decks[deck.id] = deck
                loaded_count += 1
            
            return loaded_count
        except FileNotFoundError:
            print(f"No saved decks found at {filepath}")
            return 0
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading decks: {e}")
            return 0
    
    def list_saved_decks(self) -> List[str]:
        """List all saved deck files."""
        if not os.path.exists(self.data_dir):
            return []
        
        return [f for f in os.listdir(self.data_dir) if f.endswith('.json')]