"""Build dist/pocket-responder-plugin.zip: plugin.json + README + every skill, ready for Perplexity > Plugins > Upload."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "dist" / "pocket-responder-plugin.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(ROOT / "plugin" / "plugin.json", "plugin.json")
    z.write(ROOT / "plugin" / "README.md", "README.md")
    for p in sorted((ROOT / "skill").rglob("*")):
        if p.is_file():
            z.write(p, "skills/" + p.relative_to(ROOT / "skill").as_posix())
print(f"{out.relative_to(ROOT)}: {len(zipfile.ZipFile(out).namelist())} files")
