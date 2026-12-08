import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "stats.json"
OUTPUT_FILE = ROOT / "assets" / "streak.svg"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    stats = json.load(file)

current = stats["current_streak"]
longest = stats["longest_streak"]
active = stats["active_days"]

# Progress ring (leaves a gap at the top for the flame)
RADIUS = 55
CIRCLE = 2 * math.pi * RADIUS
ARC = CIRCLE * 316 / 360
progress = min(current / longest, 1) if longest > 0 else 0
filled = ARC * progress

ring = ""
if progress > 0:
    ring = (
        f'<circle class="ring" cx="450" cy="150" r="{RADIUS}" fill="none" '
        f'stroke="url(#accent)" stroke-width="6" stroke-linecap="round" '
        f'stroke-dasharray="{filled:.2f} {CIRCLE:.2f}" '
        f'transform="rotate(-68 450 150)"/>'
    )

# Special cases
flame_opacity = 1 if current > 0 else 0.25

sparks = ""
if current > 0:
    sparks = '''
        <circle class="spark" cx="-9" cy="-22" r="1.3"/>
        <circle class="spark" cx="8" cy="-25" r="1" style="animation-delay: 0.5s"/>
        <circle class="spark" cx="-2" cy="-28" r="1.1" style="animation-delay: 1s"/>
    '''

record = ""
if current > 0 and current >= longest:
    record = '<text x="450" y="253" text-anchor="middle" class="record">New record!</text>'

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270">
<defs>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#1fb5a0"/>
        <stop offset="100%" stop-color="#7ef9c9"/>
    </linearGradient>
    <linearGradient id="flameOuter" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0%" stop-color="#1d4ed8"/>
        <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="flameMiddle" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0%" stop-color="#0ea5e9"/>
        <stop offset="100%" stop-color="#67e8f9"/>
    </linearGradient>
    <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
        <feGaussianBlur stdDeviation="3" result="blur"/>
        <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
        </feMerge>
    </filter>
</defs>

<style>
    text {{ font-family: 'Segoe UI', Arial, sans-serif; }}
    .number {{ font-size: 40px; font-weight: 700; fill: #e6edf3; }}
    .hero   {{ font-size: 48px; }}
    .label  {{ font-size: 14px; fill: #8b949e; letter-spacing: 1px; }}
    .record {{ font-size: 14px; font-weight: 700; fill: #7ef9c9; }}

    .enter {{ animation: enter 0.7s ease-out backwards; }}
    @keyframes enter {{
        from {{ opacity: 0; transform: translateY(14px); }}
        to   {{ opacity: 1; transform: translateY(0); }}
    }}

    .ring {{ animation: draw 1.6s ease-out 0.4s backwards; }}
    @keyframes draw {{
        from {{ stroke-dasharray: 0 {CIRCLE:.2f}; }}
    }}

    .flame {{ transform-box: fill-box; transform-origin: 50% 100%; }}
    .outer  {{ animation: burn 1.1s ease-in-out infinite; }}
    .middle {{ animation: burn 0.8s ease-in-out -0.3s infinite reverse; }}
    .core   {{ animation: burn 0.55s ease-in-out -0.1s infinite; }}
    @keyframes burn {{
        0%, 100% {{ transform: scale(1, 1) skewX(0deg); }}
        25%      {{ transform: scale(0.94, 1.08) skewX(4deg); }}
        50%      {{ transform: scale(1.05, 0.95) skewX(-2deg); }}
        75%      {{ transform: scale(0.96, 1.05) skewX(-5deg); }}
    }}

    .spark {{ fill: #7dd3fc; opacity: 0; animation: rise 1.6s ease-out infinite; }}
    @keyframes rise {{
        0%   {{ opacity: 0; transform: translateY(0); }}
        25%  {{ opacity: 1; }}
        100% {{ opacity: 0; transform: translateY(-18px); }}
    }}

    .bolt {{ animation: flash 3.5s linear infinite; }}
    @keyframes flash {{
        0%, 80%, 88%, 100% {{ opacity: 0.6; }}
        84%, 92%           {{ opacity: 1; }}
    }}

    .star {{
        transform-box: fill-box;
        transform-origin: center;
        animation: spin 8s linear infinite;
    }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}

    .sweep {{ animation: sweep 4s ease-in-out infinite; }}
    @keyframes sweep {{
        0%   {{ opacity: 0; transform: translateX(0); }}
        15%  {{ opacity: 1; }}
        85%  {{ opacity: 1; }}
        100% {{ opacity: 0; transform: translateX(715px); }}
    }}

    @media (prefers-reduced-motion: reduce) {{
        .enter, .ring, .flame, .spark, .bolt, .star, .sweep {{ animation: none; }}
    }}
</style>

<rect x="0.5" y="0.5" width="899" height="269" rx="12" fill="#0d1117" stroke="#30363d"/>

<text x="35" y="38" fill="#e6edf3" font-size="18" font-weight="600">CONTRIBUTION STREAKS</text>
<rect x="35" y="52" width="830" height="2" rx="1" fill="#30363d"/>
<rect class="sweep" x="35" y="52" width="115" height="2" rx="1" fill="url(#accent)"/>

<line x1="310" y1="90" x2="310" y2="230" stroke="#30363d"/>
<line x1="590" y1="90" x2="590" y2="230" stroke="#30363d"/>

<!-- Current streak -->
<g class="enter">
    <circle cx="450" cy="150" r="{RADIUS}" fill="none" stroke="#161b22" stroke-width="6"
            stroke-linecap="round" stroke-dasharray="{ARC:.2f} {CIRCLE:.2f}"
            transform="rotate(-68 450 150)"/>
    {ring}

    <g transform="translate(450, 108)" opacity="{flame_opacity}">
        <path class="flame outer" fill="url(#flameOuter)" filter="url(#glow)"
              d="M0 0 C-10 0 -15 -7 -13 -15 C-12 -21 -7 -23 -6 -29 C-3 -26 -2 -23 -2 -20 C1 -25 3 -31 1 -38 C9 -32 15 -22 14 -13 C14 -5 8 0 0 0Z"/>
        <path class="flame middle" fill="url(#flameMiddle)"
              d="M0 -1 C-7 -1 -9 -6 -8 -11 C-6 -16 -1 -18 0 -26 C5 -21 9 -15 8 -9 C8 -4 5 -1 0 -1Z"/>
        <path class="flame core" fill="#e0f2fe"
              d="M0 -2 C-4 -2 -5 -5 -4 -8 C-3 -11 0 -13 1 -17 C3 -13 5 -10 4 -7 C4 -4 3 -2 0 -2Z"/>
        {sparks}
    </g>

    <text x="450" y="168" text-anchor="middle" class="number hero">{current}</text>
    <text x="450" y="232" text-anchor="middle" class="label">CURRENT STREAK</text>
    {record}
</g>

<!-- Longest streak -->
<g class="enter" style="animation-delay: 0.2s">
    <text x="170" y="150" text-anchor="middle" class="number">{longest}</text>
    <text x="170" y="182" text-anchor="middle" class="label">LONGEST STREAK</text>
    <g transform="translate(170, 212)">
        <path class="bolt" fill="#7ef9c9" d="M3 -13 L-8 2 H-1 L-3 13 L8 -2 H1 Z"/>
    </g>
</g>

<!-- Active days -->
<g class="enter" style="animation-delay: 0.4s">
    <text x="730" y="150" text-anchor="middle" class="number">{active}</text>
    <text x="730" y="182" text-anchor="middle" class="label">ACTIVE DAYS</text>
    <g transform="translate(730, 212)">
        <path class="star" fill="#7ef9c9" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3 Z"/>
    </g>
</g>
</svg>
'''

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE.write_text(svg, encoding="utf-8")

print("Streak card generated successfully!")
print(f"Current streak: {current} days")
print(f"Longest streak: {longest} days")
print(f"Active days: {active}")