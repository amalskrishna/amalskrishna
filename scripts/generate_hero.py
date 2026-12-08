
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = ROOT / "data" / "stats.json"
SVG_FILE = ROOT / "assets" / "hero.svg"

# Read the fetched statistics
with open(DATA_FILE, "r", encoding="utf-8") as file:
    stats = json.load(file)

# Read the existing hero SVG
svg = SVG_FILE.read_text(encoding="utf-8")

# Statistics to update
fields = {
    "REPOSITORIES": stats["repositories"],
    "STARS": stats["stars"],
    "CONTRIBUTIONS": stats["contributions"],
    "FOLLOWERS": stats["followers"]
}

# Replace only the number associated with each label
for label, value in fields.items():
    pattern = (
        rf"(>{label}</text><text y=\"38\"[^>]*>)"
        rf"[\d,]+"
        rf"(</text>)"
    )

    svg, replacements = re.subn(
        pattern,
        lambda match: f"{match.group(1)}{value}{match.group(2)}",
        svg,
        count=1
    )

    if replacements != 1:
        raise ValueError(f"Could not find the {label} value in hero.svg")

# Update the SVG description too
for label, value in fields.items():
    pattern = rf"({label}: )\d+"
    svg, replacements = re.subn(
        pattern,
        lambda match: f"{match.group(1)}{value}",
        svg,
        count=1
    )

    if replacements != 1:
        raise ValueError(f"Could not update {label} in SVG description")

# Save the updated SVG
SVG_FILE.write_text(svg, encoding="utf-8")

print("Hero SVG updated successfully!")
for label, value in fields.items():
    print(f"{label}: {value}")