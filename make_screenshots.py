"""
make_screenshots.py
Builds the report figures from REAL data:
  * the code panel is copied from src/main.c (function bodies, nothing typed by hand)
  * the output panel is the real output of the compiled program, captured now
The raw captured text of every run is also saved as figN_*.txt next to each image.
Usage (from the screenshots folder):  python3 make_screenshots.py
"""
import re, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import CLexer
from pygments.token import Token

SRC = os.path.join("..", "src")
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 16)
CW = FONT.getlength("M"); LH = 22
COLS = 104
BG, PANEL, TXT = (30, 32, 38), (40, 43, 52), (220, 222, 228)
COL = {Token.Comment: (110, 170, 110), Token.Keyword: (110, 160, 240),
       Token.Name.Function: (240, 220, 140), Token.Literal.String: (230, 150, 100),
       Token.Literal.Number: (180, 220, 170), Token.Comment.Preproc: (200, 130, 200)}

def color_for(tok):
    while tok is not Token:
        if tok in COL: return COL[tok]
        tok = tok.parent
    return TXT

def get_function(src, name):
    m = re.search(r"^static \w+ %s\(.*?^}\n" % name, src, re.S | re.M)
    if not m: m = re.search(r"^\w[\w \*]* %s\(.*?^}\n" % name, src, re.S | re.M)
    return m.group(0).rstrip("\n")

def draw_code(d, x, y, code):
    cx, cy = x, y
    for tok, text in lex(code, CLexer()):
        for i, part in enumerate(text.split("\n")):
            if i > 0: cy += LH; cx = x
            if part:
                d.text((cx, cy), part, font=FONT, fill=color_for(tok)); cx += CW * len(part)
    return cy + LH

def wrap(lines):
    out = []
    for l in lines:
        out += textwrap.wrap(l, COLS, subsequent_indent="    ", drop_whitespace=False) or [""]
    return out

def make(fig_no, slug, title, command_lines, funcs, run_cmd, outfile_txt):
    src = open(os.path.join(SRC, "main.c")).read()
    code = "\n\n".join(get_function(src, f) for f in funcs)
    out = subprocess.run(run_cmd, shell=True, cwd=SRC, capture_output=True, text=True)
    output = (out.stdout + out.stderr).rstrip("\n")
    open(outfile_txt, "w").write(output + "\n")
    code_lines = code.split("\n")
    out_lines = wrap(output.split("\n")) if output else ["(no output: no errors, no warnings)"]
    cmd_lines = wrap(command_lines)
    W = int(CW * (COLS + 4)) + 20
    H = 40 + (len(code_lines) * LH + 50 if funcs else 0) + len(cmd_lines) * LH + len(out_lines) * LH + 80
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    y = 10
    d.text((14, y), title, font=BOLD, fill=(255, 255, 255)); y += 30
    if funcs:
        d.rectangle([8, y, W - 8, y + len(code_lines) * LH + 28], fill=PANEL)
        d.text((16, y + 4), "main.c (code being tested)", font=BOLD, fill=(150, 150, 160))
        y = draw_code(d, 16, y + 30, code) + 14
    d.rectangle([8, y, W - 8, H - 8], fill=(15, 15, 18))
    yy = y + 6
    for l in cmd_lines:
        d.text((16, yy), l, font=BOLD, fill=(120, 220, 120)); yy += LH
    for l in out_lines:
        d.text((16, yy), l, font=FONT, fill=(235, 235, 235)); yy += LH
    img.crop((0, 0, W, yy + 14)).save("fig%d_%s.png" % (fig_no, slug))
    return output

BUILD = "gcc -Wall -Wextra -o project main.c numberTheory.c graphTheory.c"
NUM_HELP = {"gcd": ["checkLL", "testGCD"], "prime": ["checkBool", "testIsPrime"],
            "npr": ["checkLL", "testNPr"], "ncr": ["checkLL", "testNCr"]}

# Figure 1: compile and link all three .c files with -Wall
make(1, "compile", "Figure 1: Compiling the project with gcc -Wall (no errors, no warnings)",
     ['$ echo "Student ID: 2026-260-2-202"', "$ " + BUILD, "$ echo \"gcc exit status: $?\""], [],
     'echo "Student ID: 2026-260-2-202"; ' + BUILD + '; echo "gcc exit status: $?"', "fig1_compile.txt")

# Figures 2-5: number theory
titles = {"gcd": "Figure 2: GCD test cases", "prime": "Figure 3: isPrime test cases",
          "npr": "Figure 4: nPr test cases", "ncr": "Figure 5: nCr test cases"}
n = 2
for key in ["gcd", "prime", "npr", "ncr"]:
    make(n, key, titles[key], ["$ ./project " + key], NUM_HELP[key], "./project " + key, "fig%d_%s.txt" % (n, key)); n += 1

# Figures 6-9: graph theory
G = {"graph": (6, "Figure 6: createGraph (N = 5, E = 4), edge list", ["testCreateGraph"]),
     "undirected": (7, "Figure 7: undirected graph (N = 5, E = 6), two runs, degrees and handshaking check",
                    ["checkDegreeSums", "testUndirected"]),
     "directed": (8, "Figure 8: directed graph (N = 5, E = 6), two runs, degrees and in/out sums",
                  ["checkDegreeSums", "testDirected"]),
     "invalid": (9, "Figure 9: invalid calls are handled (NULL / error message, no crash)", ["testInvalid"])}
for key, (no, title, funcs) in G.items():
    make(no, key, title, ["$ ./project " + key], funcs, "./project " + key, "fig%d_%s.txt" % (no, key))
print("done")
