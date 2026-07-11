import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


def _ensure_data_dir(data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    if not data_dir.exists():
        raise RuntimeError(f"Unable to create data directory at {data_dir}")


class HistoryStorage:
    def __init__(self, filename: Optional[Path] = None):
        data_dir = Path(__file__).resolve().parent.parent / "data"
        _ensure_data_dir(data_dir)
        self.filepath = filename or data_dir / "history.json"
        if not self.filepath.exists():
            self._save([])

    def _load(self) -> List[Dict]:
        try:
            with self.filepath.open("r", encoding="utf-8") as handle:
                return json.load(handle)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save(self, entries: List[Dict]) -> None:
        with self.filepath.open("w", encoding="utf-8") as handle:
            json.dump(entries, handle, indent=2)

    def list_entries(self) -> List[Dict]:
        return self._load()

    def add_entry(
        self,
        description: str,
        interests: List[str],
        suggestions: List[str],
        feedback: Optional[str] = None,
    ) -> Dict:
        entries = self._load()
        entry = {
            "id": len(entries) + 1,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "description": description,
            "interests": interests,
            "suggestions": suggestions,
            "feedback": feedback,
        }
        entries.append(entry)
        self._save(entries)
        return entry

    def update_feedback(self, entry_id: int, feedback: str) -> Optional[Dict]:
        entries = self._load()
        for entry in entries:
            if entry["id"] == entry_id:
                entry["feedback"] = feedback
                self._save(entries)
                return entry
        return None
