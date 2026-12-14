"""Make dist/launch-brief.zip for uploading to Claude (Customize > Skills)."""
import pathlib, zipfile

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "skills" / "launch-brief"
dist = root / "dist"
dist.mkdir(exist_ok=True)
out = dist / "launch-brief.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(skill.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store":
            z.write(p, pathlib.Path("launch-brief") / p.relative_to(skill))
print(out, f"{out.stat().st_size / 1024:.0f}KB")
