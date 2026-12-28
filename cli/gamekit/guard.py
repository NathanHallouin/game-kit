"""N'écrase jamais un fichier retouché : on retient l'empreinte de ce qu'on a généré."""
import contextlib
import hashlib
import json
from pathlib import Path

from .errors import GameError


def _store(root):
    return Path(root) / ".gamekit/hashes.json"


def _load(root):
    f = _store(root)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def modified(root, path):
    path = Path(path)
    if not path.exists():
        return False
    return _load(root).get(path.relative_to(root).as_posix()) != digest(path)


def check(root, paths, force):
    changed = [p for p in paths if modified(root, p)]
    if changed and not force:
        names = ", ".join(p.relative_to(root).as_posix() for p in changed)
        raise GameError(f"Écriture : {names} a été retouché à la main. Relance avec --force pour l'écraser.")


def record(root, paths):
    data = _load(root)
    for p in map(Path, paths):
        if p.is_file():
            data[p.relative_to(root).as_posix()] = digest(p)
    _store(root).parent.mkdir(exist_ok=True)
    _store(root).write_text(json.dumps(data, indent=1, sort_keys=True), encoding="utf-8")


@contextlib.contextmanager
def writing(root, paths):
    """Retient ce qui a été écrit pendant le bloc, même s'il est interrompu."""
    def snapshot():
        return {p: digest(p) for p in paths() if p.is_file()}

    before = snapshot()
    try:
        yield
    finally:
        record(root, [p for p, h in snapshot().items() if before.get(p) != h])
