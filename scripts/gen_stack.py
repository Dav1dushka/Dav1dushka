"""stack-trace.svg: cyber + full-stack + hardware ASCII scene for the GitHub profile."""
import random
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NOW = datetime.now(ZoneInfo("Europe/Rome"))
OUT = sys.argv[1] if len(sys.argv) > 1 else "stack-trace.svg"

random.seed(11)  # layout stays identical between runs
W, H = 900, 405
CW, LH = 7.2, 15
FS = 12
C = {"w": "#eef7d8", "p": "#c4e27a", "r": "#9bd00f", "m": "#6a9a12", "d": "#3d5a10", "k": "#22320a", "c": "#5fb3ff"}
LOOP = 6


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(x, y, s, cls, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" textLength="{len(s) * CW:.1f}"{extra}>{esc(s)}</text>'


nodes, wires, pk, fx = [], [], [], []


def box(x, y, lines, cls="p", border="m", title=None, width=None):
    w = width or (max(len(l) for l in lines) + 4)
    top = "┌" + "─" * (w - 2) + "┐"
    if title:
        top = "┌─ " + title + " " + "─" * (w - 5 - len(title)) + "┐"
    nodes.append(t(x, y, top, border))
    for i, l in enumerate(lines):
        yy = y + LH * (i + 1)
        nodes.append(t(x, yy, "│", border))
        nodes.append(t(x + (w - 1) * CW, yy, "│", border))
        if l:
            nodes.append(t(x + 2 * CW, yy, l, cls))
    nodes.append(t(x, y + LH * (len(lines) + 1), "└" + "─" * (w - 2) + "┘", border))
    top_y = y - 10
    bot_y = y + LH * (len(lines) + 1) - 4
    mid_y = (top_y + bot_y) / 2
    return {"L": (x, mid_y), "R": (x + w * CW, mid_y), "T": (x + w * CW / 2, top_y),
            "B": (x + w * CW / 2, bot_y), "x": x, "y": top_y, "w": w * CW, "h": bot_y - top_y}


def curve(p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    mx = (x1 + x2) / 2
    return f"M{x1:.1f},{y1:.1f} C{mx:.1f},{y1:.1f} {mx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"


def vline(p1, p2):
    return f"M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f}"


def chain(*segs):
    """join path segments into one continuous path (later M's become L's)"""
    out = segs[0]
    for s in segs[1:]:
        out += " L" + s[1:]
    return out


def packet(label, path, begin, cls, dur=LOOP):
    pk.append(
        f'<g><text class="{cls} pk" text-anchor="middle" dy="4">{esc(label)}</text>'
        f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}"/></g>'
    )


# ---------------- nodes -----------------------------------------------------
A = box(20, 58, ["HOST-A", "10.0.0.12"])
B = box(20, 143, ["HOST-B", "10.0.0.31"])
X = box(20, 213, ["ATTACKER", "185.220.x.x"], cls="r", border="r")

FW = box(250, 50, ["", " rule 01 ALLOW 443", " rule 04 ALLOW 53", " rule 07 DROP  22", " rule 12 DROP  *", "", "", "  ● ARMED"],
         cls="p", border="r", title="FIREWALL", width=22)

FE = box(500, 40, ["React · Vite", "dashboard :5173"], title="FRONTEND", width=21)
API = box(500, 130, ["FastAPI · async", "/api/alerts"], title="BACKEND", width=21)
DB = box(500, 220, ["PostgreSQL", "Redis cache"], title="DATA", width=21)

CPU_X, CPU_Y = 700, 88
cpu_lines = ["x86_64 · 8C/16T", "", "C0", "C1", "C2", "C3", "", "temp 61°C"]
CPU = box(CPU_X, CPU_Y, cpu_lines, cls="p", border="m", title="CPU", width=24)
# pins around the chip
pins = "╥" * 10
nodes.append(t(CPU_X + 4 * CW, CPU_Y - 16, " ".join("╥" for _ in range(9)), "d"))
nodes.append(t(CPU_X + 4 * CW, CPU_Y + LH * (len(cpu_lines) + 1) + 12, " ".join("╨" for _ in range(9)), "d"))
# core load bars
bar_x = CPU_X + 6 * CW
for i in range(4):
    y = CPU_Y + LH * (3 + i) - 9
    vals = ";".join(f"{random.randint(15, 110)}" for _ in range(7))
    fx.append(f'<rect x="{bar_x:.1f}" y="{y:.1f}" width="110" height="8" fill="#0e1504"/>')
    fx.append(
        f'<rect x="{bar_x:.1f}" y="{y:.1f}" width="40" height="8" fill="{C["r"] if i % 2 == 0 else C["m"]}">'
        f'<animate attributeName="width" values="{vals};{vals.split(";")[0]}" dur="{3 + i * 0.7:.1f}s" repeatCount="indefinite"/></rect>'
    )

# ---------------- wires -----------------------------------------------------
fw_l, fw_r = FW["x"], FW["x"] + FW["w"]
lane_in = FW["y"] + 10 + LH * 1 - 4          # empty row 1: request lane
lane_out = FW["y"] + 10 + LH * 6 - 4         # empty row 6: response lane
rule07 = FW["y"] + 10 + LH * 4 - 4           # "rule 07 DROP 22" row
inA, inB, inX = (fw_l, lane_in), (fw_l, lane_in), (fw_l, rule07)
outFE = (fw_r, lane_in)
wA = curve(A["R"], inA)
wB = curve(B["R"], inB)
wX = curve(X["R"], inX)
wFE = curve(outFE, FE["L"])
wFA = vline(FE["B"], API["T"])
wAD = vline(API["B"], DB["T"])
wAC = curve(API["R"], (CPU["x"], API["R"][1]))
wResp = curve(FE["L"], (fw_r, lane_out))
wRespA = curve((fw_l, lane_out), (B["R"][0], B["R"][1] + 6))
for d in (wA, wB, wX, wFE, wAC, wResp, wRespA):
    wires.append(f'<path d="{d}" class="wire"/>')
wires.append(f'<path d="M{fw_l:.1f},{lane_in:.1f} L{fw_r:.1f},{lane_in:.1f}" class="wire"/>')
wires.append(f'<path d="M{fw_l:.1f},{lane_out:.1f} L{fw_r:.1f},{lane_out:.1f}" class="wire"/>')

req_A = chain(wA, vline(inA, outFE), wFE)
req_B = chain(wB, vline(inB, outFE), wFE)
resp_A = chain(wResp, vline((fw_r, lane_out), (fw_l, lane_out)), wRespA)

# shift parallel up/down lanes so packets don't overlap labels
off = 9
fa_down = vline((FE["B"][0] - 34, FE["B"][1]), (API["T"][0] - 34, API["T"][1]))
fa_up = vline((API["T"][0] + 34, API["T"][1]), (FE["B"][0] + 34, FE["B"][1]))
ad_down = vline((API["B"][0] - 34, API["B"][1]), (DB["T"][0] - 34, DB["T"][1]))
ad_up = vline((DB["T"][0] + 34, DB["T"][1]), (API["B"][0] + 34, API["B"][1]))
wires.append(f'<path d="{fa_down}" class="wire"/><path d="{fa_up}" class="wire"/>'
             f'<path d="{ad_down}" class="wire"/><path d="{ad_up}" class="wire"/>')

packet("[SYN]", req_A, 0, "w")
packet("[TLS]", req_A, -3, "p")
packet("{wss}", req_B, -1.5, "p")
packet("[200 OK]", resp_A, -0.8, "c")
packet("[HTML]", resp_A, -3.8, "p")
packet("GET /api", fa_down, 0, "w", dur=2)
packet("{json}", fa_up, -1, "c", dur=2)
packet("SELECT", ad_down, -0.5, "w", dur=2)
packet("rows[12]", ad_up, -1.5, "p", dur=2)
packet("syscall", wAC, 0, "d", dur=2.4)


# ---------------- attacks: dropped at firewall --------------------------------
ATT = 3.0
for label, begin, path_src, y_at in [("[SYN:22]", 0.0, wX, rule07), ("{TXT 9f..}", -1.5, wX, rule07)]:
    pk.append(
        f'<g><text class="r pk" text-anchor="middle" dy="4">{esc(label)}'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.82;0.84;1" dur="{ATT}s" begin="{begin}s" repeatCount="indefinite"/></text>'
        f'<animateMotion dur="{ATT}s" begin="{begin}s" repeatCount="indefinite" path="{path_src}" keyPoints="0;1;1" keyTimes="0;0.83;1" calcMode="linear"/></g>'
    )
    ex, ey = fw_l - 4, y_at
    fx.append(
        f'<text x="{ex - 60:.1f}" y="{ey + 22:.1f}" class="r" style="font-size:11px" opacity="0">✕ DROP'
        f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.83;0.85;0.97;1" dur="{ATT}s" begin="{begin}s" repeatCount="indefinite"/></text>'
    )
    for s in range(7):
        ch = random.choice("#%/\\*:;$")
        dx, dy = random.uniform(-70, -10), random.uniform(-40, 40)
        fx.append(
            f'<text x="{ex:.1f}" y="{ey + 4:.1f}" class="{random.choice("rmp")}" opacity="0">{esc(ch)}'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.83;0.85;0.99;1" dur="{ATT}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dx:.0f} {dy:.0f};{dx:.0f} {dy:.0f}" keyTimes="0;0.84;0.99;1" dur="{ATT}s" begin="{begin}s" repeatCount="indefinite"/></text>'
        )
    fx.append(
        f'<rect x="{FW["x"]:.1f}" y="{FW["y"]:.1f}" width="{FW["w"]:.1f}" height="{FW["h"]:.1f}" fill="none" stroke="#9bd00f" stroke-width="2" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;.9;0;0" keyTimes="0;0.83;0.85;0.95;1" dur="{ATT}s" begin="{begin}s" repeatCount="indefinite"/></rect>'
    )

# ---------------- log ticker ------------------------------------------------
log = [
    ("ALLOW", "10.0.0.12   -> :443  TLS   GET /api/alerts      200  14ms", "p"),
    ("DROP ", "185.220.x.x -> :22   SYN   port scan            [rule 07]", "r"),
    ("QUERY", "api -> postgres     SELECT * FROM alerts      12 rows  3ms", "p"),
    ("CACHE", "api -> redis        GET alerts:latest          HIT", "p"),
    ("DROP ", "185.220.x.x -> :53   UDP   TXT 9fa3e1..  dns tunnel", "r"),
    ("CPU  ", "load 0.42  0.38  0.35   core0 71%   temp 61°C", "p"),
    ("ALERT", "beaconing 185.220.x.x every 30s  -> quarantined", "r"),
    ("ALLOW", "10.0.0.31   -> :443  WSS   live feed → dashboard", "p"),
]
LOGY = 288
N = len(log)
rows = []
for i in range(N * 2):
    act, msg, cls = log[i % N]
    ts = (NOW - timedelta(seconds=7 * (2 * N - 1 - i))).strftime("%H:%M:%S")
    y = LOGY + 22 + i * LH
    rows.append(t(16, y, ts, "d"))
    rows.append(t(16 + 10 * CW, y, act, "r" if cls == "r" else "m"))
    rows.append(t(16 + 17 * CW, y, msg, cls))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
text{{font-family:"JetBrains Mono","Fira Code",Consolas,"DejaVu Sans Mono",Menlo,monospace;font-size:{FS}px;font-weight:700;white-space:pre}}
{"".join(f".{k}{{fill:{v}}}" for k, v in C.items())}
.pk{{font-size:11px;paint-order:stroke;stroke:#040602;stroke-width:4px}}
.wire{{fill:none;stroke:#3d5a10;stroke-width:1.4;stroke-dasharray:3 5;animation:flow 1s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-16}}}}
.ticker{{animation:tick {N * 1.4:.1f}s steps({N}) infinite}}
@keyframes tick{{to{{transform:translateY(-{N * LH}px)}}}}
.cur{{animation:cur 1s steps(1) infinite}}
@keyframes cur{{50%{{opacity:0}}}}
.armed{{animation:armed 2s ease-in-out infinite}}
@keyframes armed{{50%{{opacity:.3}}}}
</style>
<defs>
<clipPath id="logclip"><rect x="0" y="{LOGY + 10}" width="{W}" height="{LH * 5 + 2}"/></clipPath>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".3"/></pattern>
</defs>
<rect width="100%" height="100%" fill="#040602"/>
{t(16, 18, "// cyber · full-stack · hardware  ::  packet → firewall → app → db → cpu", "d")}
<g class="armed">{t(W - 16 - 30 * CW, 18, "● CAPTURING eth0", "r")}</g>{t(W - 16 - 13 * CW, 18, NOW.strftime("%H:%M") + " Italy", "p")}
{chr(10).join(wires)}
{chr(10).join(nodes)}
{chr(10).join(fx)}
{chr(10).join(pk)}
<line x1="0" y1="{LOGY}" x2="{W}" y2="{LOGY}" stroke="#22320a"/>
<g clip-path="url(#logclip)"><g class="ticker">
{chr(10).join(rows)}
</g></g>
{t(16, H - 10, "> tail -f /var/log/sentinel.log", "p")}<text x="{16 + 32 * CW:.1f}" y="{H - 10}" class="r cur">█</text>
<rect width="100%" height="100%" fill="url(#scan)"/>
</svg>
'''
import os
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
open(OUT, "w").write(svg)
print(len(svg))
