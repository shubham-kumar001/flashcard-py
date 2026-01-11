import os
import sys
from datetime import datetime
from typing import Optional
from colorama import init, Fore, Style
from tabulate import tabulate

from .models import Deck, Flashcard
from .deck_manager import DeckManager
from .study_session import StudySession, StudyMode
from .spaced_repetition import ReviewQuality
from .file_handler import FileHandler

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class FlashcardCLI:
    """Command-line interface for the flashcard application."""
    
    def __init__(self):
        self.deck_manager = DeckManager()
        self.file_handler = FileHandler()
        self.current_study_session: Optional[StudySession] = None
        
        # Load saved decks on startup
        self._load_saved_decks()
    
    def _load_saved_decks(self):
        """Load saved decks from file."""
        count = self.file_handler.load_all_decks(self.deck_manager)
        if count > 0:
            print(f"{Fore.GREEN}Loaded {count} deck(s) from save file.{Style.RESET_ALL}")
    
    def _save_decks(self):
        """Save all decks to file."""
        self.file_handler.save_all_decks(self.deck_manager)
        print(f"{Fore.GREEN}Decks saved successfully.{Style.RESET_ALL}")
    
    def run(self):
        """Main application loop."""
        self._print_welcome()
        
        while True:
            try:
                choice = self._show_main_menu()
                
                if choice == '1':
                    self._create_deck()
                elif choice == '2':
                    self._list_decks()
                elif choice == '3':
                    self._study_deck()
                elif choice == '4':
                    self._manage_deck()
                elif choice == '5':
                    self._search_cards()
                elif choice == '6':
                    self._show_stats()
                elif choice == '7':
                    self._export_deck()
                elif choice == '8':
                    self._import_deck()
                elif choice == '9':
                    self._save_decks()
                    print(f"{Fore.YELLOW}Goodbye!{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}Invalid choice. Please try again.{Style.RESET_ALL}")
            
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Interrupted. Saving decks...{Style.RESET_ALL}")
                self._save_decks()
                break
            except Exception as e:
                print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
    
    def _print_welcome(self):
        """Print welcome message."""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{' '*15}FLASHCARD STUDY SYSTEM")
        print(f"{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Professional flashcard application with spaced repetition")
        print(f"Version 1.0 | {datetime.now().strftime('%Y-%m-%d')}{Style.RESET_ALL}\n")
    
    def _show_main_menu(self) -> str:
        """Display main menu and get user choice."""
        print(f"\n{Fore.BLUE}MAIN MENU{Style.RESET_ALL}")
        print("1. Create New Deck")
        print("2. List All Decks")
        print("3. Study a Deck")
        print("4. Manage Deck (Add/Edit Cards)")
        print("5. Search Cards")
        print("6. View Statistics")
        print("7. Export Deck")
        print("8. Import Deck")
        print("9. Save & Exit")
        
        return input(f"\n{Fore.GREEN}Enter your choice (1-9): {Style.RESET_ALL}").strip()
    
    def _create_deck(self):
        """Create a new flashcard deck."""
        print(f"\n{Fore.CYAN}CREATE NEW DECK{Style.RESET_ALL}")
        
        name = input("Deck name: ").strip()
        if not name:
            print(f"{Fore.RED}Deck name cannot be empty.{Style.RESET_ALL}")
            return
        
        if self.deck_manager.get_deck_by_name(name):
            print(f"{Fore.RED}A deck with that name already exists.{Style.RESET_ALL}")
            return
        
        description = input("Description (optional): ").strip()
        tags_input = input("Tags (comma-separated, optional): ").strip()
        tags = [tag.strip() for tag in tags_input.split(',')] if tags_input else []
        
        deck = self.deck_manager.create_deck(name, description, tags)
        print(f"{Fore.GREEN}Deck '{deck.name}' created successfully! (ID: {deck.id}){Style.RESET_ALL}")
    
    def _list_decks(self):
        """List all decks with statistics."""
        decks = self.deck_manager.list_decks()
        
        if not decks:
            print(f"{Fore.YELLOW}No decks found.{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}AVAILABLE DECKS{Style.RESET_ALL}")
        
        table_data = []
        for i, deck in enumerate(decks, 1):
            due_count = len(deck.get_cards_for_review())
            table_data.append([
                i,
                deck.name,
                len(deck.flashcards),
                due_count,
                ', '.join(deck.tags) if deck.tags else '-',
                deck.description[:50] + '...' if len(deck.description) > 50 else deck.description
            ])
        
        print(tabulate(table_data, 
                      headers=['#', 'Name', 'Cards', 'Due', 'Tags', 'Description'],
                      tablefmt='grid'))
    
    def _study_deck(self):
        """Start a study session for a deck."""
        deck = self._select_deck()
        if not deck:
            return
        
        print(f"\n{Fore.CYAN}STUDY MODES{Style.RESET_ALL}")
        print("1. Review Due Cards (Spaced Repetition)")
        print("2. Study New Cards")
        print("3. Study All Cards")
        print("4. Study by Tag")
        
        mode_choice = input(f"\n{Fore.GREEN}Select study mode (1-4): {Style.RESET_ALL}").strip()
        
        mode_map = {
            '1': StudyMode.REVIEW,
            '2': StudyMode.NEW,
            '3': StudyMode.ALL,
            '4': StudyMode.TAG
        }
        
        if mode_choice not in mode_map:
            print(f"{Fore.RED}Invalid choice.{Style.RESET_ALL}")
            return
        
        mode = mode_map[mode_choice]
        tag = None
        
        if mode == StudyMode.TAG:
            if deck.tags:
                print(f"\n{Fore.YELLOW}Available tags: {', '.join(deck.tags)}{Style.RESET_ALL}")
            tag = input("Enter tag to study: ").strip()
            if not tag:
                print(f"{Fore.RED}Tag cannot be empty.{Style.RESET_ALL}")
                return
        
        self.current_study_session = StudySession(deck, mode, tag)
        
        if not self.current_study_session.session_cards:
            print(f"{Fore.YELLOW}No cards to study in this mode.{Style.RESET_ALL}")
            return
        
        self._run_study_session()
    
    def _run_study_session(self):
        """Run the interactive study session."""
        session = self.current_study_session
        
        print(f"\n{Fore.CYAN}STUDY SESSION STARTED{Style.RESET_ALL}")
        print(f"Deck: {session.deck.name}")
        print(f"Mode: {session.mode.value}")
        print(f"Cards in session: {len(session.session_cards)}")
        print(f"{'='*60}")
        
        while session.has_next_card():
            card = session.get_current_card()
            reviewed, total, percentage = session.get_progress()
            
            print(f"\n{Fore.YELLOW}Card {reviewed + 1} of {total} ({percentage:.1f}%){Style.RESET_ALL}")
            print(f"\n{Fore.BLUE}QUESTION:{Style.RESET_ALL}")
            print(f"{card.question}\n")
            
            input(f"{Fore.GREEN}Press Enter to reveal answer...{Style.RESET_ALL}")
            
            print(f"\n{Fore.BLUE}ANSWER:{Style.RESET_ALL}")
            print(f"{card.answer}")
            
            if card.tags:
                print(f"{Fore.MAGENTA}Tags: {', '.join(card.tags)}{Style.RESET_ALL}")
            
            print(f"\n{Fore.CYAN}How well did you know this?{Style.RESET_ALL}")
            print("0 - Again (Complete blackout)")
            print("1 - Hard (Remembered with difficulty)")
            print("2 - Good (Correct with some effort)")
            print("3 - Easy (Perfect recall)")
            print("s - Skip (Don't rate)")
            
            while True:
                choice = input(f"\n{Fore.GREEN}Your rating (0-3 or 's'): {Style.RESET_ALL}").strip().lower()
                
                if choice == 's':
                    session.skip_card()
                    print(f"{Fore.YELLOW}Card skipped.{Style.RESET_ALL}")
                    break
                elif choice in ['0', '1', '2', '3']:
                    quality = ReviewQuality(int(choice))
                    updated_card, interval = session.submit_review(quality)
                    
                    quality_colors = {
                        ReviewQuality.AGAIN: Fore.RED,
                        ReviewQuality.HARD: Fore.YELLOW,
                        ReviewQuality.GOOD: Fore.GREEN,
                        ReviewQuality.EASY: Fore.CYAN
                    }
                    
                    print(f"{quality_colors[quality]}Rated: {quality.name}")
                    print(f"Next review in {interval} day(s){Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}Invalid input. Please enter 0-3 or 's'.{Style.RESET_ALL}")
        
        # Session complete
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"STUDY SESSION COMPLETE!{Style.RESET_ALL}")
        
        stats = session.get_stats()
        print(f"Cards reviewed: {stats['cards_reviewed']}")
        print(f"Accuracy: {stats['accuracy']}%")
        print(f"Duration: {stats['duration_seconds']:.1f} seconds")
        print(f"Cards per minute: {stats['cards_per_minute']:.1f}")
        print(f"{'='*60}{Style.RESET_ALL}")
        
        self.current_study_session = None
    
    def _manage_deck(self):
        """Manage cards in a deck."""
        deck = self._select_deck()
        if not deck:
            return
        
        while True:
            print(f"\n{Fore.CYAN}MANAGING DECK: {deck.name}{Style.RESET_ALL}")
            print(f"Cards: {len(deck.flashcards)}")
            print("\n1. Add Card")
            print("2. View Cards")
            print("3. Edit Card")
            print("4. Delete Card")
            print("5. Back to Main Menu")
            
            choice = input(f"\n{Fore.GREEN}Enter choice (1-5): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                self._add_card(deck)
            elif choice == '2':
                self._view_cards(deck)
            elif choice == '3':
                self._edit_card(deck)
            elif choice == '4':
                self._delete_card(deck)
            elif choice == '5':
                break
            else:
                print(f"{Fore.RED}Invalid choice.{Style.RESET_ALL}")
    
    def _add_card(self, deck: Deck):
        """Add a new card to a deck."""
        print(f"\n{Fore.CYAN}ADD NEW CARD{Style.RESET_ALL}")
        
        question = input("Question: ").strip()
        if not question:
            print(f"{Fore.RED}Question cannot be empty.{Style.RESET_ALL}")
            return
        
        answer = input("Answer: ").strip()
        if not answer:
            print(f"{Fore.RED}Answer cannot be empty.{Style.RESET_ALL}")
            return
        
        tags_input = input("Tags (comma-separated, optional): ").strip()
        tags = [tag.strip() for tag in tags_input.split(',')] if tags_input else []
        
        card = deck.add_flashcard(question, answer, tags)
        print(f"{Fore.GREEN}Card added successfully! (ID: {card.id}){Style.RESET_ALL}")
    
    def _view_cards(self, deck: Deck):
        """View all cards in a deck."""
        if not deck.flashcards:
            print(f"{Fore.YELLOW}No cards in this deck.{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}CARDS IN DECK: {deck.name}{Style.RESET_ALL}")
        
        for i, card in enumerate(deck.flashcards, 1):
            due_status = "✓" if card.next_review <= datetime.now() else " "
            print(f"\n{Fore.YELLOW}[{due_status}] {i}. ID: {card.id}{Style.RESET_ALL}")
            print(f"{Fore.BLUE}Q:{Style.RESET_ALL} {card.question[:100]}...")
            print(f"{Fore.BLUE}A:{Style.RESET_ALL} {card.answer[:100]}...")
            if card.tags:
                print(f"{Fore.MAGENTA}Tags: {', '.join(card.tags)}{Style.RESET_ALL}")
            print(f"Reviews: {card.repetitions} | Next: {card.next_review.strftime('%Y-%m-%d')}")
    
    def _edit_card(self, deck: Deck):
        """Edit an existing card."""
        card = self._select_card(deck)
        if not card:
            return
        
        print(f"\n{Fore.CYAN}EDITING CARD ID: {card.id}{Style.RESET_ALL}")
        print(f"Current question: {card.question}")
        new_question = input("New question (press Enter to keep): ").strip()
        if new_question:
            card.question = new_question
        
        print(f"\nCurrent answer: {card.answer}")
        new_answer = input("New answer (press Enter to keep): ").strip()
        if new_answer:
            card.answer = new_answer
        
        print(f"\nCurrent tags: {', '.join(card.tags) if card.tags else 'None'}")
        new_tags = input("New tags (comma-separated, press Enter to keep): ").strip()
        if new_tags:
            card.tags = [tag.strip() for tag in new_tags.split(',')]
        
        print(f"{Fore.GREEN}Card updated successfully!{Style.RESET_ALL}")
    
    def _delete_card(self, deck: Deck):
        """Delete a card from a deck."""
        card = self._select_card(deck)
        if not card:
            return
        
        confirm = input(f"{Fore.RED}Are you sure you want to delete this card? (y/N): {Style.RESET_ALL}").strip().lower()
        if confirm == 'y':
            if deck.remove_flashcard(card.id):
                print(f"{Fore.GREEN}Card deleted successfully.{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}Failed to delete card.{Style.RESET_ALL}")
    
    def _search_cards(self):
        """Search for cards across all decks."""
        query = input("Search query: ").strip()
        if not query:
            print(f"{Fore.RED}Search query cannot be empty.{Style.RESET_ALL}")
            return
        
        tag = input("Filter by tag (optional): ").strip()
        if tag == '':
            tag = None
        
        results = self.deck_manager.search_cards(query, tag)
        
        if not results:
            print(f"{Fore.YELLOW}No cards found.{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}SEARCH RESULTS ({len(results)} found){Style.RESET_ALL}")
        
        for deck, card in results:
            print(f"\n{Fore.YELLOW}Deck: {deck.name} | Card ID: {card.id}{Style.RESET_ALL}")
            print(f"{Fore.BLUE}Q:{Style.RESET_ALL} {card.question}")
            print(f"{Fore.BLUE}A:{Style.RESET_ALL} {card.answer}")
            if card.tags:
                print(f"{Fore.MAGENTA}Tags: {', '.join(card.tags)}{Style.RESET_ALL}")
    
    def _show_stats(self):
        """Show statistics for all decks."""
        stats = self.deck_manager.get_stats()
        
        print(f"\n{Fore.CYAN}STATISTICS{Style.RESET_ALL}")
        print(f"Total decks: {stats['total_decks']}")
        print(f"Total cards: {stats['total_cards']}")
        print(f"Cards due for review: {stats['cards_for_review']}")
        
        if stats['decks']:
            print(f"\n{Fore.YELLOW}Deck Details:{Style.RESET_ALL}")
            for deck_stats in stats['decks']:
                due_percent = (deck_stats['due'] / deck_stats['cards'] * 100) if deck_stats['cards'] > 0 else 0
                print(f"  {deck_stats['name']}: {deck_stats['cards']} cards, "
                      f"{deck_stats['due']} due ({due_percent:.1f}%)")
    
    def _export_deck(self):
        """Export a deck to a JSON file."""
        deck = self._select_deck()
        if not deck:
            return
        
        default_name = f"{deck.name.lower().replace(' ', '_')}.json"
        filename = input(f"Filename (default: {default_name}): ").strip()
        if not filename:
            filename = default_name
        
        filepath = self.file_handler.save_deck(deck, filename)
        print(f"{Fore.GREEN}Deck exported to: {filepath}{Style.RESET_ALL}")
    
    def _import_deck(self):
        """Import a deck from a JSON file."""
        saved_files = self.file_handler.list_saved_decks()
        
        if saved_files:
            print(f"\n{Fore.CYAN}Available deck files:{Style.RESET_ALL}")
            for i, filename in enumerate(saved_files, 1):
                print(f"{i}. {filename}")
            
            choice = input(f"\n{Fore.GREEN}Select file number or enter path: {Style.RESET_ALL}").strip()
            
            try:
                if choice.isdigit() and 1 <= int(choice) <= len(saved_files):
                    filepath = os.path.join(self.file_handler.data_dir, saved_files[int(choice)-1])
                else:
                    filepath = choice
            except ValueError:
                filepath = choice
        else:
            filepath = input("Enter deck file path: ").strip()
        
        deck = self.file_handler.load_deck(filepath)
        if deck:
            # Check for name conflicts
            if self.deck_manager.get_deck_by_name(deck.name):
                print(f"{Fore.YELLOW}A deck with name '{deck.name}' already exists.{Style.RESET_ALL}")
                new_name = input(f"Enter new name for imported deck (or press Enter to overwrite): ").strip()
                if new_name:
                    deck.name = new_name
            
            self.deck_manager.decks[deck.id] = deck
            print(f"{Fore.GREEN}Deck '{deck.name}' imported successfully! ({len(deck.flashcards)} cards){Style.RESET_ALL}")
    
    def _select_deck(self) -> Optional[Deck]:
        """Helper to select a deck from list."""
        decks = self.deck_manager.list_decks()
        
        if not decks:
            print(f"{Fore.YELLOW}No decks available.{Style.RESET_ALL}")
            return None
        
        self._list_decks()
        
        choice = input(f"\n{Fore.GREEN}Enter deck number (or 'c' to cancel): {Style.RESET_ALL}").strip()
        
        if choice.lower() == 'c':
            return None
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(decks):
                return decks[index]
            else:
                print(f"{Fore.RED}Invalid deck number.{Style.RESET_ALL}")
                return None
        except ValueError:
            # Try to find by name or ID
            for deck in decks:
                if deck.id == choice or deck.name.lower() == choice.lower():
                    return deck
            
            print(f"{Fore.RED}Deck not found.{Style.RESET_ALL}")
            return None
    
    def _select_card(self, deck: Deck) -> Optional[Flashcard]:
        """Helper to select a card from deck."""
        if not deck.flashcards:
            print(f"{Fore.YELLOW}No cards in this deck.{Style.RESET_ALL}")
            return None
        
        self._view_cards(deck)
        
        choice = input(f"\n{Fore.GREEN}Enter card number or ID (or 'c' to cancel): {Style.RESET_ALL}").strip()
        
        if choice.lower() == 'c':
            return None
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(deck.flashcards):
                return deck.flashcards[index]
            else:
                print(f"{Fore.RED}Invalid card number.{Style.RESET_ALL}")
                return None
        except ValueError:
            # Try to find by ID
            card = deck.get_flashcard(choice)
            if card:
                return card
            
            print(f"{Fore.RED}Card not found.{Style.RESET_ALL}")
            return None