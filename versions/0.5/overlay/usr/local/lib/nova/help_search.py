import re
from pathlib import Path

DOCS = Path("/usr/share/nova/help")

def search(query, limit=3):
    words = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    if not words:
        return []
    found = []
    for path in DOCS.glob("*.md"):
        try:
            text = path.read_text(encoding="utf-8")
            lower = text.lower()
            score = sum(3 if w in path.stem.lower() else min(2, lower.count(w)) for w in words)
            if score:
                found.append((score, path.stem, text))
        except OSError:
            pass
    return sorted(found, key=lambda item: (-item[0], item[1]))[:limit]
