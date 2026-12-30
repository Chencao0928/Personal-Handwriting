"""Build a portable skill archive from reviewed paths only, independent of Git."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = """
.gitattributes .gitignore CHANGELOG.md CONTRIBUTING.md LICENSE README.md README.zh-CN.md SKILL.md THIRD_PARTY.md
agents/openai.yaml package.json package-lock.json requirements.txt requirements-ocr.txt
references/english.md references/providers.md references/workflow.md
scripts/english.py scripts/export.py scripts/layout.py scripts/notes.py scripts/paper.py
scripts/prepare.py scripts/proof.py scripts/providers.py scripts/rhythm.py scripts/style.py
scripts/trace.cjs tests/test_english.py tests/test_skill.py tools/package_skill.py
examples/comparisons/NOTES.md
examples/comparisons/zh-regular.zh.jpg examples/comparisons/zh-running.zh.jpg
examples/comparisons/zh-fast.zh.jpg examples/comparisons/en-upright.zh.jpg
examples/comparisons/en-loose.zh.jpg examples/comparisons/en-joined.zh.jpg
examples/comparisons/zh-regular.en.jpg examples/comparisons/zh-running.en.jpg
examples/comparisons/zh-fast.en.jpg examples/comparisons/en-upright.en.jpg
examples/comparisons/en-loose.en.jpg examples/comparisons/en-joined.en.jpg
examples/gallery/CREDITS.md
examples/gallery/zh-source.jpg examples/gallery/zh-result.png
examples/gallery/cursive-source.jpg examples/gallery/cursive-result.png
examples/gallery/print-source.png examples/gallery/print-result.png
examples/airmail.pdf examples/banner.jpg examples/content.txt examples/english-ink.png examples/english-preview.png
examples/english-sample.png examples/english.txt examples/ink.png examples/line12.png examples/sample.png
""".split()


def main():
    def read(name):
        return (ROOT/name).read_text(encoding="utf-8")

    package = json.loads(read("package.json"))
    lock = json.loads(read("package-lock.json"))
    version = package["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a numeric release version")
    if not version == lock["version"] == lock["packages"][""]["version"]:
        raise ValueError("Inconsistent package versions")
    for name in ("README.md", "README.zh-CN.md", "CHANGELOG.md"):
        if "v"+version not in read(name):
            raise ValueError("Update "+name)
    if "LicenseRef-MITNC-1.1" not in read("LICENSE"):
        raise ValueError("Review license before publishing")
    if len(FILES) != len(set(FILES)):
        raise ValueError("Duplicate files")
    out = ROOT/"dist"
    out.mkdir(exist_ok=True)
    archive = out/f"personal-handwriting-v{version}.zip"
    tmp = archive.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        for name in sorted(FILES):
            path = ROOT/name
            if not path.is_file() or path.resolve() != path or ".." in path.parts:
                raise ValueError(name)
            data = path.read_bytes()
            if path.suffix not in (".png", ".jpg", ".pdf"):
                text = read(name)
                if re.search(r"(?i)[a-z]:[\\/]users[\\/]|/home/[A-Za-z0-9_][^/\s]+/|sk-[a-zA-Z0-9_-]{24,}", text):
                    raise ValueError(f"Check for private paths or credentials in {name}")
                if path.suffix == ".md":
                    for link in re.findall(r"\]\(([^)]+)\)", text):
                        if link.startswith("#"):
                            if not any(line.lower() == "## "+link[1:].lower() for line in text.splitlines()):
                                raise ValueError(f"Missing heading {link} in {name}")
                        elif not link.startswith("https://"):
                            target = (path.parent/link).resolve().relative_to(ROOT).as_posix()
                            if target not in FILES:
                                raise ValueError(f"Missing {target}")
                data = text.encode("utf-8")
            entry = zipfile.ZipInfo("personal-handwriting/"+name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None or len(z.namelist()) != len(FILES):
            raise ValueError("Archive verification failed")
    tmp.replace(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(f"{archive.name}  {len(FILES)} files  {digest}")


if __name__ == "__main__":
    main()
