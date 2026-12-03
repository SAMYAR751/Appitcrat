
from datetime import datetime, timezone
from uuid import uuid4

from app.core.storage import load_data, save_data


class NotesService:

    @staticmethod
    def get_all():
        data = load_data()
        return data.get("notes", [])

    @staticmethod
    def get_by_id(note_id):
        for note in NotesService.get_all():
            if note.get("id") == note_id:
                return note

        return None

    @staticmethod
    def create(title, content):
        data = load_data()

        note = {
            "id": str(uuid4()),
            "title": title.strip(),
            "content": content.strip(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }

        data.setdefault("notes", []).append(note)
        save_data(data)

        return note

    @staticmethod
    def update(note_id, title, content):
        data = load_data()

        for note in data.get("notes", []):
            if note.get("id") == note_id:
                note["title"] = title.strip()
                note["content"] = content.strip()
                note["updated_at"] = datetime.now(
                    timezone.utc
                ).isoformat()

                save_data(data)
                return note

        return None

    @staticmethod
    def delete(note_id):
        data = load_data()
        notes = data.get("notes", [])

        new_notes = [
            note for note in notes
            if note.get("id") != note_id
        ]

        if len(new_notes) == len(notes):
            return False

        data["notes"] = new_notes
        save_data(data)

        return True
