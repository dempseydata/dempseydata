"""Draw the profile hero artwork: writes hero.svg next to this file.

Then run `node render.mjs` to add the title and write ../assets/hero.jpg.
"""
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
AMB, GOLD, MINT, CY, ICE = (255, 157, 60), (255, 201, 110), (127, 240, 208), (67, 216, 255), (205, 246, 255)


def mix(stops, t):
    t = max(0, min(1, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    a, b, f = stops[i], stops[i + 1], t - i
    return '#%02x%02x%02x' % tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))


def sm(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def smooth(pts):
    o = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for a, b in zip(pts[1:], pts[2:]):
        o += f'Q{a[0]:.1f} {a[1]:.1f} {(a[0]+b[0])/2:.1f} {(a[1]+b[1])/2:.1f}'
    return o


def poly(pts):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)


def cub(a, b, c, d, n):
    out = []
    for k in range(n + 1):
        t = k / n
        u = 1 - t
        out.append(tuple(u**3*a[i] + 3*u*u*t*b[i] + 3*u*t*t*c[i] + t**3*d[i] for i in (0, 1)))
    return out


def save(name, body, extra='', glow=True, cx=1430):
    g = f'<g filter="url(#gl)" opacity=".7">{body}</g>' if glow else ''
    open(os.path.join(HERE, f'{name}.svg'), 'w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 700" width="1920" height="700"><defs>
<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="{cx}" cy="350" r="1250"><stop offset="0" stop-color="#0a5fc4"/><stop offset=".28" stop-color="#063a86"/><stop offset=".62" stop-color="#03173c"/><stop offset="1" stop-color="#010714"/></radialGradient>
<linearGradient id="flow" gradientUnits="userSpaceOnUse" x1="740" x2="1920" y1="0" y2="0"><stop offset="0" stop-color="#ff9d3c" stop-opacity="0"/><stop offset=".12" stop-color="#ff9d3c"/><stop offset=".36" stop-color="#ffc96e"/><stop offset=".52" stop-color="#7ff0d0"/><stop offset=".7" stop-color="#43d8ff"/><stop offset="1" stop-color="#a8ecff"/></linearGradient>
<filter id="gl" filterUnits="userSpaceOnUse" x="0" y="-200" width="2100" height="1100"><feGaussianBlur stdDeviation="8"/></filter>{extra}</defs>
<rect width="1920" height="700" fill="url(#bg)"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">{g}{body}</g></svg>''')


rnd = random.Random(12)
colors = ['url(#rb)'] * 5
LANE = '#5cc4ff'
lanes = [130, 240, 350, 460, 570]
bars = [[(1530, 120), (1730, 130)], [(1590, 160), (1815, 70)], [(1510, 130), (1700, 170)], [(1620, 110), (1780, 95)], [(1550, 190), (1800, 80)]]
R, LX, LY = 122, 1215, 300
BOT = LY + R
b = ''
top = ''
for i, col in enumerate(colors):
    y0, off, lane = 95 + i * 128, (i - 2) * 12, lanes[i]
    app = cub((765, y0), (960, y0), (1000, BOT), (LX, BOT), 90)
    loop = [(LX + R * math.sin(a), LY + R * math.cos(a)) for a in (2 * math.pi * k / 90 for k in range(1, 91))]
    out = cub((LX, BOT), (LX + 150, BOT), (1330, lane), (1490, lane), 60)[1:] + [(x, lane) for x in range(1500, 1950, 10)]
    C = app + loop + out
    split = len(app) + len(loop)
    for j in range(4):
        f, p1, am = rnd.uniform(.03, .05), rnd.uniform(0, 6.28), rnd.uniform(24, 48)
        pts, s_ = [], 0
        for n, (x, y) in enumerate(C):
            q, r = C[max(0, n - 1)], C[min(len(C) - 1, n + 1)]
            ddx, ddy = r[0] - q[0], r[1] - q[1]
            m = math.hypot(ddx, ddy) or 1
            s_ += math.hypot(x - q[0], y - q[1])
            k = 1 - sm(150, 390, s_)
            if i == 0: w = math.sin(f * s_ + p1)
            elif i == 1: w = 2 / math.pi * math.asin(math.sin(1.6 * f * s_ + p1))
            elif i == 2: w = math.sin(f * s_ + p1) + .7 * math.sin(2.7 * f * s_ + j)
            elif i == 3: w = math.copysign(1, math.sin(.9 * f * s_ + p1)) * .8
            else: w = math.sin(.00046 * s_ * s_ + p1)
            # lane spacing inside the loop eases away once each stream has its own lane
            hold = 1 if n < split else 1 - sm(0, 60, n - split)
            strand_gap = (j - 1.5) * (2.3 if n < split else 2.3 - 1.0 * sm(0, 60, n - split))
            o = off * hold + strand_gap + am * w * k
            pts.append((x - ddy / m * o, y + ddx / m * o))
        sw = 1.2 + .45 * (j % 3)
        for h in range(0, 24, 2):
            b += f'<path d="{poly(pts[h:h+3])}" stroke="{col}" stroke-width="{sw}" opacity="{(h + 1) / 26:.2f}"/>'
        b += f'<path d="{poly(pts[24:])}" stroke="{col}" stroke-width="{sw}"/>'
    for x, w in bars[i]:
        top += f'<rect x="{x}" y="{lane-15}" width="{w}" height="30" rx="15" fill="#06306f"/><rect x="{x}" y="{lane-15}" width="{w}" height="30" rx="15" fill="{LANE}" fill-opacity=".30" stroke="{LANE}" stroke-width="2"/>'
        # milestone diamond closes each piece of work
        mx = x + w + 1
        top += f'<path d="M{mx-13} {lane}L{mx} {lane-13}L{mx+13} {lane}L{mx} {lane+13}Z" fill="{LANE}" stroke="#eafcff" stroke-width="1.6"/>'
save('hero', b + top, extra='<linearGradient id="rb" gradientUnits="userSpaceOnUse" x1="765" x2="1500" y1="0" y2="0"><stop offset="0" stop-color="#ff3b3b"/><stop offset=".40" stop-color="#ff5a55"/><stop offset=".61" stop-color="#b57bc4"/><stop offset=".80" stop-color="#5fb2ff"/><stop offset="1" stop-color="#5cc4ff"/></linearGradient>', cx=1300)
