"""Read local build inputs in place. No launcher, user data or network access is needed."""

import hashlib
import io
import json
import zipfile
from pathlib import Path

from PIL import Image

CLIENT_SHA256 = "499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99"
STAY_TRUE_SHA256 = "4ba60e5e757d90386f94a37964fef50b1d02bc4987d8cbeb77f47c0f1eeadf4c"
ROOT = Path(__file__).resolve().parents[1]
a = "assets/minecraft/"
ts = a + "textures/"
base = ts + "block/"
sets = [set(), set()]
paths = set()
jar = st = None
work = lab = ROOT / "dist"


def checked_archive(path, expected, label):
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"{label}: file not found: {path}")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(
            f"{label}: unexpected SHA-256 {digest}. See README.md for the supported version."
        )
    return zipfile.ZipFile(path)


def configure(client, stay_true=None, out_dir=None):
    global jar, st, work, lab
    if jar is not None:
        raise RuntimeError("Use a new process for each build.")
    jar = checked_archive(client, CLIENT_SHA256, "Java Edition 1.21.1")
    if stay_true:
        st = checked_archive(stay_true, STAY_TRUE_SHA256, "Stay True 1.21")
    if st:
        sets[0].update(st.namelist())
    sets[1].update(jar.namelist())
    paths.update(sets[0] | sets[1])
    work = lab = Path(out_dir or work).resolve()
    work.mkdir(parents=True, exist_ok=True)


def close_archives():
    for stream in (st, jar):
        if stream is not None:
            stream.close()


def savejson(p, d):
    p.write_text(
        json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8", newline="\n"
    )


def getjson(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def first(n):
    return st if n in sets[0] else jar


def src(n):
    return first(n).read(n)


def orig(n):
    return json.loads(src(n))


def img(n):
    return Image.open(io.BytesIO(src(n))).convert("RGBA")
