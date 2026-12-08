import json
import os
import random
from datetime import date
from html import escape

INPUT_FILE = "data/stats.json"
OUTPUT_FILE = "assets/contributions.svg"

WIDTH = 900
HEIGHT = 205

BACKGROUND = "#0d1117"
TEXT = "#e6edf3"
MUTED = "#8b949e"
BORDER = "#30363d"

# Aurora: empty day first, busiest day last
PALETTE = ["#161b22", "#123c46", "#136f72", "#1fb5a0", "#7ef9c9"]

CELL_SIZE = 11
CELL_GAP = 4
STEP = CELL_SIZE + CELL_GAP

START_X = 48
START_Y = 64

# Animation timing (seconds)
WEEK_DELAY = 0.028
DAY_DELAY = 0.045
TWINKLE_START = 2.5
TWINKLE_SPREAD = 3.0
TWINKLE_MIN_LEVEL = 3  # 3 = two brightest shades, 1 = all active days

EMOJIS = ["✨", "🌙", "⭐", "🚀", "👾", "🌸", "🔥", "💫"]
EMOJI_COUNT = 12

MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

STYLE = """
    <style>
        text { font-family: Arial, sans-serif; }

        .cell {
            transform-box: fill-box;
            transform-origin: center;
            animation: pop 0.5s ease-out backwards;
        }

        .twinkle {
            animation-name: pop, twinkle;
            animation-timing-function: ease-out, ease-in-out;
            animation-iteration-count: 1, infinite;
            animation-fill-mode: backwards, none;
        }

        .emoji {
            animation:
                appear 0.5s ease-out backwards,
                float 3s ease-in-out infinite;
        }

        @keyframes pop {
            from { opacity: 0; transform: scale(0.2); }
            to   { opacity: 1; transform: scale(1); }
        }

        @keyframes twinkle {
            0%, 100% { opacity: 1; }
            50%      { opacity: 0.35; }
        }

        @keyframes appear {
            from { opacity: 0; }
            to   { opacity: 1; }
        }

        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50%      { transform: translateY(-3px); }
        }

        @media (prefers-reduced-motion: reduce) {
            .cell, .emoji { animation: none; }
            .twinkle { animation-name: none; }
        }
    </style>
"""


def load_stats():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_thresholds(days):
    """Split active days into four roughly equal groups."""
    active = sorted(day["count"] for day in days if day["count"] > 0)

    if not active:
        return [0, 0, 0]

    return [active[int((len(active) - 1) * q)] for q in (0.25, 0.5, 0.75)]


def get_level(count, thresholds):
    if count <= 0:
        return 0

    return 1 + sum(count > limit for limit in thresholds)


def get_position(day_date, first_date):
    """Return the week column and weekday row for a date."""
    current_date = date.fromisoformat(day_date)
    elapsed = (current_date - first_date).days
    week = (elapsed + first_date.weekday()) // 7

    return week, current_date.weekday()


def get_animation(level, delay, day_date):
    """Return the CSS class and inline timing for one square."""
    if level < TWINKLE_MIN_LEVEL:
        return "cell", f"animation-delay: {delay:.3f}s"

    # Seeded by date, so the output stays the same between runs
    rng = random.Random(day_date)
    start = TWINKLE_START + rng.uniform(0, TWINKLE_SPREAD)
    duration = rng.uniform(1.8, 3.2)

    style = (
        f"animation-delay: {delay:.3f}s, {start:.3f}s; "
        f"animation-duration: 0.5s, {duration:.3f}s"
    )

    return "cell twinkle", style


def generate_cells(days, thresholds):
    first_date = date.fromisoformat(days[0]["date"])

    cells = []
    months = []
    previous_month = None

    for day in days:
        week, weekday = get_position(day["date"], first_date)

        x = START_X + week * STEP
        y = START_Y + weekday * STEP

        count = day["count"]
        level = get_level(count, thresholds)

        delay = week * WEEK_DELAY + weekday * DAY_DELAY
        css_class, style = get_animation(level, delay, day["date"])

        word = "contribution" if count == 1 else "contributions"

        cells.append(
            f'<rect class="{css_class}" x="{x}" y="{y}" '
            f'width="{CELL_SIZE}" height="{CELL_SIZE}" rx="2.5" '
            f'fill="{PALETTE[level]}" style="{style}">'
            f'<title>{escape(day["date"])}: {count} {word}</title>'
            f'</rect>'
        )

        month = date.fromisoformat(day["date"]).month

        if month != previous_month:
            months.append((x, MONTHS[month - 1]))
            previous_month = month

    # Avoid overlapping labels when the first month is very short
    if len(months) > 1 and months[1][0] - months[0][0] < 2 * STEP + 1:
        months.pop(0)

    return cells, months


def generate_emojis(days):
    """Place floating emojis on random days with no contributions."""
    first_date = date.fromisoformat(days[0]["date"])
    empty_days = [day for day in days if day["count"] == 0]

    # Seeded by the latest date, so positions change once a day
    rng = random.Random(days[-1]["date"])
    chosen = rng.sample(empty_days, min(EMOJI_COUNT, len(empty_days)))

    emojis = []

    for day in chosen:
        week, weekday = get_position(day["date"], first_date)

        x = START_X + week * STEP + CELL_SIZE / 2
        y = START_Y + weekday * STEP + CELL_SIZE - 2

        float_start = 2.8 + rng.uniform(0, 2)

        emojis.append(
            f'<text class="emoji" x="{x}" y="{y}" font-size="10" '
            f'text-anchor="middle" '
            f'style="animation-delay: 2.3s, {float_start:.3f}s">'
            f'{rng.choice(EMOJIS)}</text>'
        )

    return "\n".join(emojis)


def generate_svg(stats):
    days = sorted(stats["contribution_days"], key=lambda day: day["date"])

    if not days:
        raise ValueError("No contribution days found in stats.json")

    cells, months = generate_cells(days, get_thresholds(days))

    month_labels = "\n".join(
        f'<text x="{x}" y="49" fill="{MUTED}" font-size="11">{name}</text>'
        for x, name in months
    )

    weekday_labels = "\n".join(
        f'<text x="12" y="{START_Y + index * STEP + 9}" '
        f'fill="{MUTED}" font-size="10">{label}</text>'
        for index, label in ((0, "Mon"), (2, "Wed"), (4, "Fri"))
    )

    legend = "\n".join(
        f'<rect x="{58 + i * STEP}" y="178" width="{CELL_SIZE}" '
        f'height="{CELL_SIZE}" rx="2.5" fill="{color}"/>'
        for i, color in enumerate(PALETTE)
    )

    cell_markup = "\n".join(cells)
    emoji_markup = generate_emojis(days)
    total = stats["contributions"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{WIDTH}" height="{HEIGHT}"
    viewBox="0 0 {WIDTH} {HEIGHT}">
    {STYLE}
    <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}"
          rx="12" fill="{BACKGROUND}" stroke="{BORDER}"/>

    <text x="24" y="27" fill="{TEXT}" font-size="15" font-weight="bold">
        {total} contributions in the last year
    </text>

    {month_labels}
    {weekday_labels}
    {cell_markup}
    {emoji_markup}

    <text x="24" y="187" fill="{MUTED}" font-size="10">Less</text>
    {legend}
    <text x="138" y="187" fill="{MUTED}" font-size="10">More</text>
</svg>"""


def main():
    print("Loading contribution data...")
    stats = load_stats()

    print("Generating contribution heatmap...")
    svg = generate_svg(stats)

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(svg)

    print(f"Contribution heatmap generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()