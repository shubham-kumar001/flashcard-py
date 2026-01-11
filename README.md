# Flashcard Study System 🎓

A professional, command-line based flashcard application with spaced repetition (SM2 algorithm) to optimize your learning and memory retention.

![Flashcard System](https://img.shields.io/badge/Version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

### 📚 Core Functionality
- **Spaced Repetition System (SM2)** - Automatically schedules reviews based on your performance
- **Multiple Study Modes** - Review due cards, study new cards, or study all cards
- **Deck Management** - Create, edit, delete, and organize flashcards into decks
- **Tagging System** - Organize cards with custom tags for filtered studying
- **Search Functionality** - Search across all decks by content or tags

### 📊 Progress Tracking
- **Detailed Statistics** - Track your learning progress with accuracy metrics
- **Study Session Analytics** - Cards reviewed, accuracy %, time spent
- **Deck Statistics** - Cards due, total cards, review intervals

### 💾 Data Management
- **Automatic Saving** - Data persistence with JSON storage
- **Import/Export** - Share decks via JSON files
- **Backup Support** - Easy backup and restore functionality

### 🎨 User Experience
- **Colorful CLI Interface** - Easy-to-use with color coding
- **Keyboard Shortcuts** - Quick navigation and review
- **Progress Indicators** - Visual progress during study sessions

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project:**
```bash
git clone <repository-url>
cd flashcard_app
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
python main.py
```

### Alternative: Using pip
```bash
pip install flashcard-study-system
flashcards
```

## 📁 Project Structure

```
flashcard_app/
├── main.py                 # Application entry point
├── requirements.txt        # Dependencies
├── README.md              # This documentation
├── data/                  # Data storage directory
│   └── decks.json         # Default save file
├── src/                   # Source code modules
│   ├── __init__.py        # Package initialization
│   ├── models.py          # Data models (Flashcard, Deck)
│   ├── deck_manager.py    # Deck management logic
│   ├── study_session.py   # Study session management
│   ├── spaced_repetition.py # SM2 algorithm implementation
│   ├── file_handler.py    # File I/O operations
│   └── cli.py             # Command-line interface
└── tests/                 # Unit tests
    ├── __init__.py        # Test package initialization
    └── test_models.py     # Test cases
```

## 🎯 How to Use

### Creating Your First Deck
1. Run `python main.py`
2. Select option `1` to create a new deck
3. Enter deck name, description, and optional tags
4. Add flashcards to your deck

### Studying Cards
1. Select option `3` to study a deck
2. Choose a study mode:
   - **Review**: Only cards due for review
   - **New**: Cards you haven't studied before
   - **All**: All cards in the deck
   - **Tag**: Cards with specific tags
3. Rate each card (0-3) based on your recall

### Card Rating System
During study sessions, rate each card:
- **0 - Again**: Complete blackout
- **1 - Hard**: Remembered with difficulty
- **2 - Good**: Correct with some effort  
- **3 - Easy**: Perfect recall

## 📈 Spaced Repetition Algorithm

The application uses the SuperMemo SM2 algorithm:

```
Interval = Previous Interval × Ease Factor
Ease Factor adjusts based on performance:
  - Good rating: Ease factor increases slightly
  - Hard rating: Ease factor decreases
  - Minimum ease factor: 1.3
```

This ensures you review cards just before you're likely to forget them.

## 🔧 Advanced Features

### Import/Export Decks
- **Export**: Save decks as JSON files for sharing
- **Import**: Load decks from JSON files
- **Backup**: Automatic backup of all decks

### Search Functionality
- Search across all decks by keyword
- Filter by tags
- View results with deck context

### Statistics Dashboard
- Overall progress tracking
- Deck-specific metrics
- Study session analytics

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_models.py

# Run with verbose output
python -m pytest -v
```

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'src'`
**Solution**: Make sure you're running from the `flashcard_app/` directory containing `main.py`

**Issue**: `ImportError: No module named 'colorama'`
**Solution**: Install dependencies: `pip install -r requirements.txt`

**Issue**: Folder named `flashcard.py` causing errors
**Solution**: Rename folder to `flashcard_app` (without `.py` extension)

### Windows Specific
```bash
# If you encounter encoding issues
chcp 65001  # Set UTF-8 encoding

# Run with Python 3 explicitly
py -3 main.py
```

## 📚 Example Use Cases

### Language Learning
```yaml
Deck: Spanish Vocabulary
- Cards: 500+ words with translations
- Tags: verbs, nouns, adjectives
- Study mode: Spaced repetition for optimal retention
```

### Exam Preparation
```yaml
Deck: Biology 101
- Cards: Key concepts, definitions, diagrams
- Tags: chapter1, chapter2, important
- Feature: Focus on difficult cards
```

### Professional Certification
```yaml
Deck: AWS Solutions Architect
- Cards: Service details, best practices
- Tags: compute, storage, networking
- Benefit: Track progress toward certification
```

## 🔄 Development

### Adding New Features
1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests if applicable
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints where possible
- Add docstrings for public methods
- Write unit tests for new functionality

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- Based on the **SuperMemo SM2 algorithm** for spaced repetition
- Inspired by **Anki** and other SRS applications
- Uses **Colorama** for cross-platform terminal colors
- Built with ❤️ for learners everywhere

## 📞 Support

If you encounter any issues or have questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Search for similar issues
3. Create a new issue with details about your problem

## 🚀 Roadmap

- [ ] Web interface
- [ ] Mobile app
- [ ] Cloud synchronization
- [ ] Multimedia support (images, audio)
- [ ] Advanced statistics and analytics
- [ ] Plugin system for custom algorithms
- [ ] Collaborative decks
- [ ] API for third-party integration

---

Made with ❤️ for effective learning. Happy studying! 📚✨
