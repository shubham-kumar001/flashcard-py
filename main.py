#!/usr/bin/env python3
"""
Flashcard Study System
A professional flashcard application with spaced repetition.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from cli import FlashcardCLI

def main():
    """Main entry point for the application."""
    try:
        app = FlashcardCLI()
        app.run()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()