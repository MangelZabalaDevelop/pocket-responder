"""Build dist/pocket-responder-plugin.zip: plugin.json + README + every skill, ready for Perplexity > Plugins > Upload.
The zip is reproducible (fixed dates and permissions, stored without compression): building it again on a clean
checkout, on any machine, gives the same bytes."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "dist" / "pocket-responder-plugin.zip"
out.parent.mkdir(exist_ok=True)


def add(z: zipfile.ZipFile, src: Path, name: str) -> None:
    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_STORED            # no compression: identical bytes with any zlib version
    info.external_attr = 0o644 << 16
    info.create_system = 3                              # Unix, on every machine that builds it
    z.writestr(info, src.read_bytes())


with zipfile.ZipFile(out, "w") as z:
    add(z, ROOT / "plugin" / "plugin.json", "plugin.json")
    add(z, ROOT / "plugin" / "README.md", "README.md")
    for p in sorted((ROOT / "skill").rglob("*")):
        if p.is_file():
            add(z, p, "skills/" + p.relative_to(ROOT / "skill").as_posix())
print(f"{out.relative_to(ROOT)}: {len(zipfile.ZipFile(out).namelist())} files")
