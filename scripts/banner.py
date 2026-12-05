"""Trajectory banner: open-loop plan (dashed) vs closed-loop rollout (solid, drifting).

Writes banner.svg. Colors come from CSS custom properties so the same SVG works
inline in the mockup page; the README version swaps them for a prefers-color-scheme block.
Usage: python scripts/banner.py assets/banner.svg --standalone
"""
import math
import sys

W, H = 840, 200
X0, X1 = 380, 738          # drawing area for the trajectories
YC = 128                   # lane centre


def plan(t):
    # gentle left-turn plan
    x = X0 + (X1 - X0) * t
    y = YC - 70 * (t ** 2)
    return x, y


def rollout(t):
    # follows the plan, then drifts as its own actions change what it sees
    x, y = plan(t)
    drift = 150 * max(0.0, t - 0.3) ** 1.8
    wobble = 2.5 * math.sin(10 * t) * t
    return x, y + drift + wobble


def path(fn, n=80):
    pts = [fn(i / n) for i in range(n + 1)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def build(standalone):
    if standalone:
        style = """<style>
  svg { --ink:#1f2328; --mute:#59636e; --hair:#d0d7de; --accent:#0969da; }
  @media (prefers-color-scheme: dark) { svg { --ink:#e6edf3; --mute:#9198a1; --hair:#30363d; --accent:#4493f8; } }
  .name { font: 600 30px -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; fill: var(--ink); letter-spacing: -0.3px; }
  .sub  { font: 400 14px -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; fill: var(--mute); }
  .lbl  { font: 500 11px ui-monospace, SFMono-Regular, Menlo, monospace; fill: var(--mute); letter-spacing: 0.4px; }
</style>"""
    else:
        style = ""
    lanes = []
    for dy in (-36, 36):
        lanes.append(f'<path d="{path(lambda t, dy=dy: (plan(t)[0], plan(t)[1] + dy))}" '
                     f'fill="none" stroke="var(--hair)" stroke-width="1"/>')
    dots = []
    for i in range(0, 11):
        t = i / 10
        x, y = rollout(t)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="var(--accent)"/>')
    px, py = plan(1)
    rx, ry = rollout(1)
    gap = ry - py
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img"
  aria-label="Hongwei Ruan. A planned trajectory and the closed-loop rollout that drifts away from it.">
{style}
<text class="name" x="24" y="96">Hongwei Ruan</text>
<text class="sub" x="24" y="124">Closed-loop driving · neural simulation</text>
<text class="sub" x="24" y="146">M.S. CS @ UC San Diego · AVL × VAIL</text>
{''.join(lanes)}
<path d="{path(plan)}" fill="none" stroke="var(--mute)" stroke-width="1.2" stroke-dasharray="4 4"/>
<path d="{path(rollout)}" fill="none" stroke="var(--accent)" stroke-width="1.6"/>
{''.join(dots)}
<text class="lbl" x="{px - 6:.0f}" y="{py - 12:.0f}" text-anchor="end">open-loop plan</text>
<text class="lbl" x="{rx - 6:.0f}" y="{ry + 22:.0f}" text-anchor="end">closed-loop rollout</text>
<line x1="{px + 10:.1f}" y1="{py:.1f}" x2="{px + 10:.1f}" y2="{ry:.1f}" stroke="var(--mute)" stroke-width="0.8"/>
<text class="lbl" x="{px + 18:.0f}" y="{(py + ry) / 2 + 4:.0f}">OL–CL gap</text>
</svg>'''
    return svg


if __name__ == "__main__":
    out = sys.argv[1]
    with open(out, "w") as f:
        f.write(build("--standalone" in sys.argv))
