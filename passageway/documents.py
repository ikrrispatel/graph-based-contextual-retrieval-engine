import hashlib
import json
import os
import re
import stat
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple


def terms(text: str) -> list[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())


@dataclass(frozen=True)
class Document:
    key: str
    text: str
    meta: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        for value, limit in [(self.key, 512), (self.text, 200000)]:
            if (
                not isinstance(value, str)
                or not value.strip()
                or len(value) > limit
                or "\0" in value
            ):
                raise ValueError("invalid source")
            value.encode()
        if (
            not isinstance(self.meta, dict)
            or not all(isinstance(x, str) for pair in self.meta.items() for x in pair)
            or len(json.dumps(self.meta)) > 8192
        ):
            raise ValueError("metadata")
        json.dumps(self.meta, ensure_ascii=False).encode()

    @property
    def digest(self):
        return hashlib.sha256(self.text.encode()).hexdigest()


class Passage(NamedTuple):
    key: str
    start: int
    end: int
    text: str


def windows(doc: Document, size=120, overlap=16, smart=True) -> list[Passage]:
    """Count whitespace-delimited units, keep original Unicode indices."""
    if not 0 <= overlap < size <= 512:
        raise ValueError("window bounds")
    matches = list(re.finditer(r"\S+", doc.text))
    i = 0
    out = []
    while i < len(matches):
        j = min(i + size, len(matches))
        if smart and j < len(matches):
            candidates = range(j, max(i + overlap + 1, i + size // 2) - 1, -1)
            heads = [
                k
                for k in candidates
                if matches[k].group().startswith("#")
                and "\n" in doc.text[matches[k - 1].end() : matches[k].start()]
            ]
            stops = [
                k
                for k in candidates
                if matches[k - 1].group().endswith((".", "!", "?"))
            ]
            j = (heads or stops or [j])[0]
        a, b = matches[i].start(), matches[j - 1].end()
        out.append(Passage(doc.key, a, b, doc.text[a:b]))
        if j == len(matches):
            break
        i = j - overlap
    return out


def read(root: Path, name: str) -> Document:
    p = root / name
    if (
        name != Path(name).name
        or p.suffix not in (".md", ".txt", ".json")
        or p.is_symlink()
        or not p.is_file()
    ):
        raise ValueError("expected regular file under input directory")
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("regular file required")
        raw = f.read(800001)
    if len(raw) > 800000:
        raise ValueError("file too large")
    text = raw.decode()
    if p.suffix == ".json":
        obj = json.loads(text)
        if (
            not isinstance(obj, dict)
            or set(obj) - {"key", "text", "meta"}
            or "text" not in obj
        ):
            raise ValueError("schema")
        return Document(obj.get("key", name), obj["text"], obj.get("meta", {}))
    return Document(name, text)
