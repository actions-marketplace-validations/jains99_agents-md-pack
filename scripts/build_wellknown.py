import gzip, hashlib, io, json, os, re, sys, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(ROOT, "skills", "agents-md")
OUT_DIR = os.path.join(ROOT, "docs", ".well-known", "agent-skills")
ARCHIVE_NAME = "agents-md.tar.gz"
INDEX_NAME = "index.json"
SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"

def frontmatter(text):
    out = {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        out[k.strip()] = v.strip().strip(chr(34))
    return out

def build_archive():
    files = []
    for dirpath, dirnames, filenames in os.walk(SKILL_DIR):
        dirnames.sort()
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, SKILL_DIR).replace(os.sep, "/")
            files.append((rel, full))
    files.sort()
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tf:
            for rel, full in files:
                data = open(full, "rb").read()
                info = tarfile.TarInfo(rel)
                info.size = len(data)
                info.mtime = 0
                info.mode = 0o644
                info.uid = 0
                info.gid = 0
                info.uname = ""
                info.gname = ""
                tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()

def render():
    skill = open(os.path.join(SKILL_DIR, "SKILL.md"), encoding="utf-8").read()
    fm = frontmatter(skill)
    name = fm.get("name")
    desc = fm.get("description")
    if not name or not desc:
        raise SystemExit("SKILL.md frontmatter is missing name or description")
    if len(desc) > 1024:
        raise SystemExit("description is over 1024 characters")
    archive = build_archive()
    digest = "sha256:" + hashlib.sha256(archive).hexdigest()
    index = {
        "$schema": SCHEMA,
        "skills": [
            {
                "name": name,
                "type": "archive",
                "description": desc,
                "url": ARCHIVE_NAME,
                "digest": digest,
            }
        ],
    }
    idx_bytes = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return archive, idx_bytes

def main():
    archive, idx = render()
    check = "--check" in sys.argv[1:]
    paths = [(os.path.join(OUT_DIR, ARCHIVE_NAME), archive), (os.path.join(OUT_DIR, INDEX_NAME), idx)]
    if check:
        stale = []
        for p, data in paths:
            try:
                cur = open(p, "rb").read()
            except OSError:
                cur = None
            if cur != data:
                stale.append(os.path.relpath(p, ROOT))
        if stale:
            print("stale well-known files:", ", ".join(stale))
            print("run: python3 scripts/build_wellknown.py")
            return 1
        print("well-known index is current")
        return 0
    os.makedirs(OUT_DIR, exist_ok=True)
    for p, data in paths:
        with open(p, "wb") as fh:
            fh.write(data)
        print("wrote", os.path.relpath(p, ROOT), len(data), "bytes")
    return 0

if __name__ == "__main__":
    sys.exit(main())
