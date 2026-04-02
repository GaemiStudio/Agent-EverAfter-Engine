# shared/memory_manager.py

import json
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional, List

# Base paths
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

WEDDING_STATE_PATH = DATA_DIR / "wedding_state.json"
WEDDING_NOTES_PATH = DATA_DIR / "wedding_notes.txt"


# ---- Chroma vector store (optional) --------------------------------------
_chroma_client = None
_chroma_collection = None

try:
    import chromadb
    from chromadb.utils import embedding_functions

    _CHROMA_DIR = DATA_DIR / "chroma_db"
    _CHROMA_DIR.mkdir(exist_ok=True)

    _EMBEDDING_FN = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    _chroma_client = chromadb.PersistentClient(path=str(_CHROMA_DIR))

    try:
        _chroma_collection = _chroma_client.get_collection(
            name="wedding_memory",
            embedding_function=_EMBEDDING_FN,
        )
    except Exception:
        _chroma_collection = _chroma_client.create_collection(
            name="wedding_memory",
            embedding_function=_EMBEDDING_FN,
        )
except Exception:
    # If Chroma or sentence-transformers isn't installed, fall back to file-only
    _chroma_client = None
    _chroma_collection = None


# ---- Default schema for new weddings ---------------------------------------

DEFAULT_WEDDING_STATE: Dict[str, Any] = {
    "couple": {
        "partner1_name": "",
        "partner2_name": "",
        "pronouns": "",
        "contact_email": "",
    },
    "event": {
        "date": "",              # ISO date string, e.g. "2026-05-14"
        "city": "",
        "estimated_guests": 0,
        "ceremony_style": "",
        "reception_style": "",
    },
    "preferences": {
        "overall_vibe": "",
        "colors": [],
        "must_haves": [],
        "dealbreakers": [],
    },
    "constraints": {
        "budget_total": 0,
        "hard_end_time": "",     # e.g. "22:00"
        "accessibility_needs": "",
    },
}


# ---- Core helpers -----------------------------------------------------------

def load_wedding_state() -> Dict[str, Any]:
    """Load the current wedding_state.json, or return a default structure."""
    if not WEDDING_STATE_PATH.exists():
        save_wedding_state(DEFAULT_WEDDING_STATE)
        return DEFAULT_WEDDING_STATE.copy()

    with open(WEDDING_STATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_wedding_state(state: Dict[str, Any]) -> None:
    """Overwrite wedding_state.json with the given dict."""
    with open(WEDDING_STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def append_notes(section_title: str, content: str) -> None:
    """
    Append a labeled section to wedding_notes.txt.
    The file is automatically created if it doesn't exist.
    """
    timestamp = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    header = f"\n\n=== {section_title.upper()} ===\n[{timestamp}]\n"

    with open(WEDDING_NOTES_PATH, "a", encoding="utf-8") as f:
        f.write(header)
        f.write(content.strip())
        f.write("\n")

    # If Chroma is available, index this note for semantic search.
    if _chroma_collection is not None:
        try:
            doc_id = f"note:{timestamp}"
            _chroma_collection.upsert(
                ids=[doc_id],
                documents=[content.strip()],
                metadatas=[{"section": section_title, "timestamp": timestamp}],
            )
        except Exception:
            pass


# ---- Optional: pretty human-readable summary for intake ---------------------

def build_intake_summary(state: Dict[str, Any]) -> str:
    """Create a short human-readable summary of the intake JSON."""
    couple = state.get("couple", {})
    event = state.get("event", {})
    prefs = state.get("preferences", {})
    constraints = state.get("constraints", {})

    lines = [
        f"Couple: {couple.get('partner1_name', '').strip()} & {couple.get('partner2_name', '').strip()}",
        f"Pronouns: {couple.get('pronouns', '')}",
        f"Contact: {couple.get('contact_email', '')}",
        "",
        f"Date / Location: {event.get('date', '')} in {event.get('city', '')}",
        f"Guests: {event.get('estimated_guests', 0)}",
        f"Ceremony style: {event.get('ceremony_style', '')}",
        f"Reception style: {event.get('reception_style', '')}",
        "",
        f"Overall vibe: {prefs.get('overall_vibe', '')}",
        f"Colors: {', '.join(prefs.get('colors', []))}",
        f"Must-haves: {', '.join(prefs.get('must_haves', []))}",
        f"Dealbreakers: {', '.join(prefs.get('dealbreakers', []))}",
        "",
        f"Total budget: {constraints.get('budget_total', 0)}",
        f"Hard end time: {constraints.get('hard_end_time', '')}",
        f"Accessibility: {constraints.get('accessibility_needs', '')}",
    ]

    return "\n".join(lines)


# ---- Vector memory helpers -----------------------------------------------

def upsert_memory(doc_id: str, text: str, metadata: Optional[Dict[str, Any]] = None) -> None:
    """Add or update a single document in the vector store (best-effort).

    If the Chroma client is not available, this is a no-op.
    """
    if _chroma_collection is None:
        return
    try:
        _chroma_collection.upsert(
            ids=[doc_id],
            documents=[text],
            metadatas=[metadata or {}],
        )
    except Exception:
        pass


def query_memory(query_text: str, n_results: int = 5) -> Dict[str, List]:
    """Query the vector store; returns the raw Chroma query result dict.

    If Chroma is not available, returns an empty result dict.
    """
    if _chroma_collection is None:
        return {"ids": [], "documents": [], "distances": [], "metadatas": []}

    return _chroma_collection.query(query_texts=[query_text], n_results=n_results)


def index_wedding_state(state: Optional[Dict[str, Any]] = None) -> None:
    """Serialize and index key parts of the wedding state for semantic search.

    Writes short textual summaries for `couple`, `event`, `preferences`,
    and `constraints` into the vector store under document IDs prefixed with
    `state:`. Uses upsert so re-indexing is always safe.
    """
    if _chroma_collection is None:
        return

    if state is None:
        state = load_wedding_state()

    couple = state.get("couple", {})
    event = state.get("event", {})
    prefs = state.get("preferences", {})
    constraints = state.get("constraints", {})

    blocks = [
        ("couple", f"Couple: {couple.get('partner1_name','')} & {couple.get('partner2_name','')}. Contact: {couple.get('contact_email','')}. Pronouns: {couple.get('pronouns','')}."),
        ("event", f"Date: {event.get('date','')}. Location: {event.get('city','')}. Guests: {event.get('estimated_guests',0)}. Ceremony: {event.get('ceremony_style','')}. Reception: {event.get('reception_style','')}."),
        ("preferences", f"Vibe: {prefs.get('overall_vibe','')}. Colors: {', '.join(prefs.get('colors',[]))}. Must-haves: {', '.join(prefs.get('must_haves',[]))}. Dealbreakers: {', '.join(prefs.get('dealbreakers',[]))}."),
        ("constraints", f"Budget: {constraints.get('budget_total',0)}. Hard end: {constraints.get('hard_end_time','')}. Accessibility: {constraints.get('accessibility_needs','')}."),
    ]

    for key, text in blocks:
        try:
            _chroma_collection.upsert(
                ids=[f"state:{key}"],
                documents=[text],
                metadatas=[{"key": key}],
            )
        except Exception:
            pass
