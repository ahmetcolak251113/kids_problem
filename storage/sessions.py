# storage/sessions.py
import os, json, uuid, time
from typing import List, Dict, Optional

DATA_DIR = os.path.join("data", "sessions")

def _ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def _session_path(session_id: str) -> str:
    return os.path.join(DATA_DIR, f"{session_id}.json")

def list_sessions() -> List[Dict]:
    """
    Kayıtlı tüm oturumları (id, title, updated_at) döndür.
    """
    _ensure_dir()
    items = []
    for name in os.listdir(DATA_DIR):
        if not name.endswith(".json"):
            continue
        sid = name[:-5]
        try:
            with open(_session_path(sid), "r", encoding="utf-8") as f:
                data = json.load(f)
            items.append({
                "id": sid,
                "title": data.get("title", f"Chat {sid[:8]}"),
                "updated_at": data.get("updated_at", 0),
            })
        except Exception:
            continue
    # en son güncellenen en üstte
    items.sort(key=lambda x: x["updated_at"], reverse=True)
    return items

def create_session(title: Optional[str] = None) -> Dict:
    _ensure_dir()
    sid = str(uuid.uuid4())
    now = time.time()
    data = {
        "id": sid,
        "title": title or "Yeni Sohbet",
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }
    with open(_session_path(sid), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data

def load_session(session_id: str) -> Optional[Dict]:
    _ensure_dir()
    path = _session_path(session_id)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_session(session_id: str, messages: List[Dict[str, str]], title: Optional[str] = None) -> None:
    _ensure_dir()
    path = _session_path(session_id)
    data = load_session(session_id) or {"id": session_id, "messages": []}
    data["messages"] = messages
    if title is not None and title.strip():
        data["title"] = title.strip()
    data["updated_at"] = time.time()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def delete_session(session_id: str) -> None:
    _ensure_dir()
    path = _session_path(session_id)
    if os.path.exists(path):
        os.remove(path)
