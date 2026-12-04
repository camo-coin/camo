# CAMO: social images in the blaze-orange look (Dec 2026). Run: python3 make_social.py
# Writes camo-profile.svg (square profile picture for X / Telegram; they crop it to a circle) and
# x-header.svg (1500 x 500 banner for X). Render to PNG with any browser (or the Playwright snippet in PROJECT-LOG).
# The logo itself (camo-logo.svg, camo-app-icon.svg) is unchanged.
import base64, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
BLAZE, BLAZE_DEEP, BLAZE_DARK = '#F58A1F', '#B8641C', '#9A5418'
icon = open(os.path.join(HERE, 'camo-app-icon.svg')).read()

# Profile picture: square (no rounded corners; the platforms crop a circle), a few blaze threads in the camo outside
# the badge, and a thin blaze ring around the cream badge.
random.seed(1215)
prof = icon.replace('<rect width="400" height="400" rx="88"/>', '<rect width="400" height="400"/>')
cells = list(re.finditer(r'<rect x="(\d+)" y="(\d+)" width="20.5" height="20.5" fill="(#[0-9A-F]{6})"/>', prof))
def in_view(x, y):        # inside the circle the platforms show, outside the cream badge
    d = ((x + 10 - 200) ** 2 + (y + 10 - 200) ** 2) ** 0.5
    return 140 < d < 180
picks = random.sample([m for m in cells if in_view(int(m.group(1)), int(m.group(2)))], 9)
for i, m in enumerate(picks):
    new = m.group(0).replace(m.group(3), (BLAZE, BLAZE_DEEP, BLAZE_DARK)[i % 3])
    prof = prof.replace(m.group(0), new, 1)
prof = prof.replace('<circle cx="200" cy="200" r="118" fill="#F2EFE6"/>',
                    f'<circle cx="200" cy="200" r="124" fill="none" stroke="{BLAZE}" stroke-width="5"/>'
                    '<circle cx="200" cy="200" r="118" fill="#F2EFE6"/>', 1)
prof = prof.replace('aria-label="CAMO app icon"', 'aria-label="CAMO"')
open(os.path.join(HERE, 'camo-profile.svg'), 'w').write(prof)

# X header 1500 x 500. X puts the round profile picture over the bottom-left, so the text sits centre-right.
W, H, C = 1500, 500, 25
greens = ['#1E2620', '#232C25', '#283228', '#2D372C', '#30382F', '#1A201C']
random.seed(1797357600)
px = []
for y in range(0, H, C):
    for x in range(0, W, C):
        c = random.choice(greens)
        if random.random() < 0.02 and not (430 < x < 1180 and 120 < y < 400):
            c = random.choice((BLAZE_DARK, BLAZE_DEEP, BLAZE))
        px.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="{c}"/>')
def b64(name):
    return 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(HERE, '..', '..', '..', 'website', 'assets',
                                                                             'seals', name)).read().encode()).decode()
head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<rect width="{W}" height="{H}" fill="#151A16"/><g shape-rendering="crispEdges">{''.join(px)}</g>
<rect width="{W}" height="{H}" fill="#0B0F0C" opacity="0.25"/>
<text x="470" y="215" font-family="Chakra Petch, Inter, sans-serif" font-weight="700" font-size="104" fill="#E7E9E2" letter-spacing="10">CAMO</text>
<text x="474" y="268" font-family="JetBrains Mono, monospace" font-size="26" fill="{BLAZE}" letter-spacing="6">PRIVATE DIGITAL CASH</text>
<text x="474" y="320" font-family="Inter, sans-serif" font-size="24" fill="#B9C2B1">Hidden in plain sight. Fair launch Dec 15, 2026 · 18:00 UTC</text>
<text x="474" y="362" font-family="JetBrains Mono, monospace" font-size="20" fill="#9AA593" letter-spacing="2">camocoin.org</text>
<image href="{b64('seal-watch-peek.svg')}" x="1220" y="369" width="240" height="125"/>
<image href="{b64('seal-scout-peek.svg')}" x="1000" y="390" width="200" height="104"/>
<rect x="0" y="{H-6}" width="{W}" height="6" fill="{BLAZE}"/>
</svg>'''
open(os.path.join(HERE, 'x-header.svg'), 'w').write(head)
print('wrote camo-profile.svg, x-header.svg')
