import json
from datetime import datetime
from pathlib import Path


class HistoryStore:
    """Persist question and answer history in a local JSON file."""

    def __init__(self, path="history.json"):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return []

        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        return data if isinstance(data, list) else []

    def add_entry(self, question, answer, file_name):
        entries = self.load()
        entries.append(
            {
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "file_name": file_name,
                "question": question,
                "answer": answer,
            }
        )
        self.save(entries)

    def save(self, entries):
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(entries, file, indent=2, ensure_ascii=False)
