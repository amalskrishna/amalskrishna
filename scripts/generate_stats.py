
import json
import os
from html import escape
from datetime import datetime

INPUT_FILE = "data/stats.json"
OUTPUT_FILE = "assets/stats.svg"

WIDTH = 760
HEIGHT = 290

BACKGROUND = "#0d1117"
CARD_BACKGROUND = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT = "#58a6ff"


def load_stats():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def create_card(x, y, label, value):
    return f"""
    <rect x="{x}" y="{y}" width="224" height="78"
          rx="10" fill="{CARD_BACKGROUND}"
          stroke="{BORDER}"/>

    <text x="{x + 18}" y="{y + 28}"
          fill="{MUTED}" font-size="13"
          font-family="Arial">{escape(label)}</text>

    <text x="{x + 18}" y="{y + 59}"
          fill="{TEXT}" font-size="25"
          font-weight="bold" font-family="Arial">{escape(str(value))}</text>

    <circle cx="{x + 198}" cy="{y + 19}" r="4"
            fill="{ACCENT}"/>
    """


def generate_svg(stats):
    metrics = [
        ("Repositories", stats["repositories"]),
        ("Total Stars", stats["stars"]),
        ("Followers", stats["followers"]),
        ("Contributions", stats["contributions"]),
        ("Active Days", stats["active_days"]),
        ("Current Streak", f'{stats["current_streak"]} days')
    ]

    cards = ""

    positions = [
        (24, 82), (268, 82), (512, 82),
        (24, 176), (268, 176), (512, 176)
    ]

    for (label, value), (x, y) in zip(metrics, positions):
        cards += create_card(x, y, label, value)

    updated = stats.get("last_updated", "")

    if updated:
        updated = datetime.fromisoformat(
            updated.replace("Z", "+00:00")
        ).strftime("%d %b %Y")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{WIDTH}" height="{HEIGHT}"
    viewBox="0 0 {WIDTH} {HEIGHT}">

    <rect width="100%" height="100%" rx="14"
          fill="{BACKGROUND}"/>

    <text x="24" y="35" fill="{TEXT}"
          font-size="21" font-weight="bold"
          font-family="Arial">GitHub Statistics</text>

    <text x="24" y="57" fill="{MUTED}"
          font-size="12" font-family="Arial">
          @{escape(stats["username"])}
    </text>

    {cards}

    <text x="24" y="278" fill="{MUTED}"
          font-size="11" font-family="Arial">
          Last updated: {escape(updated)}
    </text>

    <text x="736" y="278" fill="{ACCENT}"
          font-size="11" text-anchor="end"
          font-family="Arial">Longest streak: {stats["longest_streak"]} days</text>

    </svg>"""

    return svg


def main():
    print("Loading statistics...")

    stats = load_stats()

    print("Generating SVG card...")

    svg = generate_svg(stats)

    os.makedirs("assets", exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(svg)

    print(f"Statistics card generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
