"""
flashcard.py — single-file CLI flashcards app (Windows-friendly)

Usage examples (run from the folder that contains this file):
  py flashcard.py add
  py flashcard.py review
  py flashcard.py list
  py flashcard.py edit <id>
  py flashcard.py export out.json
  py flashcard.py import in.json
  py flashcard.py stats

Data file created automatically: flashcards.json
Works with Python 3.8+
"""

import json
import sys
import argparse
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import uuid
import textwrap

DATA_FILE = "flashcards.json"
DATE_FMT = "%Y-%m-%d"

def load_data() -> Dict[str, Any]:
    if not os.path.exists(DATA_FILE):
        return {"cards": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception:
            # corrupted file -> back up and return empty
            bak = DATA_FILE + ".bak"
            os.rename(DATA_FILE, bak)
            print(f"Warning: {DATA_FILE} was invalid JSON. Backed up to {bak}. Starting fresh.")
            return {"cards": []}

def save_data(d: Dict[str, Any]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def find_card(data: Dict[str, Any], card_id: str) -> Optional[Dict[str, Any]]:
    for c in data["cards"]:
        if c["id"] == card_id:
            return c
    return None

def today_str() -> str:
    return datetime.utcnow().strftime(DATE_FMT)

def next_review_date(days: int) -> str:
    return (datetime.utcnow() + timedelta(days=days)).strftime(DATE_FMT)

def schedule_after_quality(card: Dict[str, Any], q: int) -> None:
    ef = card.get("ef", 2.5)
    interval = card.get("interval", 0)
    reps = card.get("repetitions", 0)

    if q < 3:
        reps = 0
        interval = 1
    else:
        reps += 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = max(1, round(interval * ef))
        ef = ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        if ef < 1.3:
            ef = 1.3

    card["ef"] = round(ef, 2)
    card["interval"] = max(1, int(interval))
    card["repetitions"] = int(reps)
    card["due_date"] = next_review_date(card["interval"])
    card["last_review"] = today_str()

def cmd_add(args):
    data = load_data()
    try:
        front = input("Front (question/prompt): ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return
    if not front:
        print("Front can't be empty.")
        return
    back = input("Back (answer/explanation): ").strip()
    tags_input = input("Tags (comma separated, optional): ").strip()
    tags = [t.strip() for t in tags_input.split(",") if t.strip()]

    card = {
        "id": str(uuid.uuid4())[:8],
        "front": front,
        "back": back,
        "tags": tags,
        "created": today_str(),
        "ef": 2.5,
        "interval": 0,
        "repetitions": 0,
        "due_date": today_str(),
        "last_review": None,
        "history": []
    }
    data["cards"].append(card)
    save_data(data)
    print(f"Added card {card['id']}")

def cmd_list(args):
    data = load_data()
    cards = data["cards"]
    if not cards:
        print("No cards yet. Add with: py flashcard.py add")
        return
    if args.tag:
        cards = [c for c in cards if args.tag in c.get("tags", [])]
    cards.sort(key=lambda c: (c.get("due_date", "9999-99-99"), c.get("created", "")))
    for c in cards:
        print(f"ID: {c['id']}")
        print(f" Front : {c['front']}")
        print(f" Back  : {textwrap.shorten(c['back'], width=80)}")
        print(f" Tags  : {', '.join(c.get('tags',[])) or '-'}")
        print(f" Due   : {c.get('due_date')}  EF:{c.get('ef')} Reps:{c.get('repetitions')} Interval:{c.get('interval')}d")
        print("-" * 40)

def cmd_edit(args):
    if not args.id:
        print("Usage: py flashcard.py edit <id>")
        return
    data = load_data()
    card = find_card(data, args.id)
    if not card:
        print("Card not found.")
        return
    print("Leave blank to keep current value.")
    new_front = input(f"Front [{card['front']}]: ").strip()
    new_back = input(f"Back [{card['back']}]: ").strip()
    new_tags = input(f"Tags (comma separated) [{', '.join(card.get('tags',[]))}]: ").strip()
    if new_front:
        card["front"] = new_front
    if new_back:
        card["back"] = new_back
    if new_tags:
        card["tags"] = [t.strip() for t in new_tags.split(",") if t.strip()]
    save_data(data)
    print("Card updated.")

def due_cards(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    today = datetime.utcnow().date()
    due = []
    for c in data["cards"]:
        d_str = c.get("due_date", today_str())
        try:
            d = datetime.strptime(d_str, DATE_FMT).date()
        except Exception:
            d = today
        if d <= today:
            due.append(c)
    return due

def ask_quality() -> int:
    print("\nRate your answer quality (0-5):")
    print("5: perfect, 4: correct with hesitation, 3: correct after thinking, 2: incorrect but fixable, 1: wrong, 0: blank")
    while True:
        val = input("Quality (0-5): ").strip()
        if val.isdigit() and 0 <= int(val) <= 5:
            return int(val)
        print("Enter a number 0..5.")

def cmd_review(args):
    data = load_data()
    due = due_cards(data)
    if not due:
        print("No cards due for review today.")
        return
    print(f"{len(due)} card(s) due for review.\n")
    for c in due:
        print("="*60)
        print(f"Card ID: {c['id']}")
        print(f"Front: {c['front']}")
        input("Press Enter to show the answer...")
        print(f"\nBack: {c['back']}\n")
        q = ask_quality()
        h = {"date": today_str(), "quality": q}
        c.setdefault("history", []).append(h)
        schedule_after_quality(c, q)
        print(f"Next review: {c['due_date']}  EF={c['ef']} interval={c['interval']}d reps={c['repetitions']}")
        save_data(data)
    print("\nReview session complete.")

def cmd_export(args):
    data = load_data()
    out = args.file
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Exported data to {out}")

def cmd_import(args):
    if not os.path.exists(args.file):
        print("File not found.")
        return
    with open(args.file, "r", encoding="utf-8") as f:
        incoming = json.load(f)
    data = load_data()
    existing_ids = {c["id"] for c in data["cards"]}
    added = 0
    for c in incoming.get("cards", []):
        if c.get("id") in existing_ids:
            c["id"] = str(uuid.uuid4())[:8]
        data["cards"].append(c)
        added += 1
    save_data(data)
    print(f"Imported {added} cards.")

def cmd_stats(args):
    data = load_data()
    cards = data["cards"]
    total = len(cards)
    due = len(due_cards(data))
    learned = sum(1 for c in cards if c.get("repetitions",0) >= 3)
    avg_ef = round(sum(c.get("ef",2.5) for c in cards)/total,2) if total else 0
    print(f"Total cards: {total}")
    print(f"Due today : {due}")
    print(f"Learned (reps >= 3): {learned}")
    print(f"Average EF : {avg_ef}")
    tag_counts = {}
    for c in cards:
        for t in c.get("tags", []):
            tag_counts[t] = tag_counts.get(t, 0) + 1
    if tag_counts:
        top = sorted(tag_counts.items(), key=lambda x: -x[1])[:5]
        print("Top tags:")
        for t, cnt in top:
            print(f"  {t} ({cnt})")

def cmd_delete(args):
    if not args.id:
        print("Usage: py flashcard.py delete <id>")
        return
    data = load_data()
    card = find_card(data, args.id)
    if not card:
        print("Card not found.")
        return
    confirm = input(f"Are you sure you want to delete card {args.id}? (y/N): ").lower()
    if confirm == "y":
        data["cards"] = [c for c in data["cards"] if c["id"] != args.id]
        save_data(data)
        print("Deleted.")
    else:
        print("Canceled.")

def cmd_show(args):
    if not args.id:
        print("Usage: py flashcard.py show <id>")
        return
    data = load_data()
    c = find_card(data, args.id)
    if not c:
        print("Card not found.")
        return
    print(json.dumps(c, indent=2, ensure_ascii=False))

def build_parser():
    p = argparse.ArgumentParser(description="Single-file flashcards CLI (Windows-friendly)")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("add", help="Add a new flashcard")
    l = sub.add_parser("list", help="List all cards")
    l.add_argument("--tag", help="Filter by tag", default=None)
    e = sub.add_parser("edit", help="Edit card")
    e.add_argument("id", nargs="?", help="Card id")
    s = sub.add_parser("show", help="Show one card JSON")
    s.add_argument("id", nargs="?", help="Card id")
    sub.add_parser("review", help="Review due cards")
    ex = sub.add_parser("export", help="Export all data to file")
    ex.add_argument("file", help="Output filename")
    im = sub.add_parser("import", help="Import data from file")
    im.add_argument("file", help="Input filename")
    sub.add_parser("stats", help="Show stats")
    d = sub.add_parser("delete", help="Delete a card")
    d.add_argument("id", nargs="?", help="Card id")
    return p

def main():
    parser = build_parser()
    args = parser.parse_args()
    cmd = args.cmd
    if cmd == "add":
        cmd_add(args)
    elif cmd == "list":
        cmd_list(args)
    elif cmd == "edit":
        cmd_edit(args)
    elif cmd == "review":
        cmd_review(args)
    elif cmd == "export":
        cmd_export(args)
    elif cmd == "import":
        cmd_import(args)
    elif cmd == "stats":
        cmd_stats(args)
    elif cmd == "delete":
        cmd_delete(args)
    elif cmd == "show":
        cmd_show(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
