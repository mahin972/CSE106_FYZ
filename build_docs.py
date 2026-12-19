"""
build_docs.py - builds the report and user manual PDFs for the CSE106 project.

Usage (from the docs_src folder):
  python3 build_docs.py --date "20 December 2026" \
      --link-nt "https://github.com/<user>/<repo>/blob/main/src/numberTheory.c" \
      --link-gt "https://github.com/<user>/<repo>/blob/main/src/graphTheory.c"
Needs:  pip install reportlab
Figures come from ../screenshots (real program runs); examples from ../examples.
"""
import argparse, os, re, html
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Preformatted, Table,
                                TableStyle, Image, PageBreak, KeepTogether)
from reportlab.lib.utils import ImageReader

ap = argparse.ArgumentParser()
ap.add_argument("--date", default="[SUBMISSION DATE - fill in]")
ap.add_argument("--link-nt", default="[PASTE PUBLIC LINK TO numberTheory.c HERE]")
ap.add_argument("--link-gt", default="[PASTE PUBLIC LINK TO graphTheory.c HERE]")
args = ap.parse_args()

NAME, SID, SECTION = "Md.Shahorial Al Mahin", "2026-260-2-202", "12"
COURSE, INSTR = "CSE106 Discrete Mathematics", "Puja Chakraborty"
PROJECT = "Custom C Header Files for Number Theory and Graph Theory"
ROOT = os.path.join("..")
OUT = os.path.join(ROOT, "submission")

# ---------------- styles ----------------
ss = getSampleStyleSheet()
BODY = ParagraphStyle("body", parent=ss["BodyText"], fontName="Helvetica", fontSize=10.5, leading=14.5, spaceAfter=6)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16, spaceBefore=10, spaceAfter=8, textColor=colors.HexColor("#1F3A5F"))
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#1F3A5F"))
H3 = ParagraphStyle("h3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=11, spaceBefore=6, spaceAfter=3)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=8.6, leading=10.8, backColor=colors.HexColor("#F3F4F7"),
                      borderPadding=5, leftIndent=4, rightIndent=4, spaceBefore=4, spaceAfter=8)
CAP = ParagraphStyle("cap", parent=BODY, fontName="Helvetica-Oblique", fontSize=9.5, leading=12.5, alignment=TA_CENTER, spaceAfter=10)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=9.3, leading=12, spaceAfter=0)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="Helvetica-Bold")
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=16, bulletIndent=4, spaceAfter=3)
TITLE = ParagraphStyle("title", parent=BODY, fontName="Helvetica-Bold", fontSize=22, leading=28, alignment=TA_CENTER, textColor=colors.HexColor("#1F3A5F"))
CEN = ParagraphStyle("cen", parent=BODY, alignment=TA_CENTER, fontSize=12, leading=18)

def esc(t): return html.escape(t, quote=False)
def P(t, st=BODY): return Paragraph(t, st)
def bullets(items): return [Paragraph(i, BUL, bulletText="\u2022") for i in items]
def code(t): return Preformatted(t.strip("\n"), CODE)
def ph(v):  # highlight placeholders the student still has to fill in
    return ('<font backColor="#FFF176"><b>%s</b></font>' % esc(v)) if v.startswith("[") else esc(v)

def table(rows, widths, header=True):
    data = [[Paragraph(c, CELLB if (header and i == 0) or j == 0 else CELL) for j, c in enumerate(r)] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9AA3B2")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE4F0")))
    t.setStyle(TableStyle(st)); return t

def figure(fname, caption, maxw=6.75 * inch, maxh=8.3 * inch):
    path = os.path.join(ROOT, "screenshots", fname)
    w, h = ImageReader(path).getSize()
    s = min(maxw / w, maxh / h)
    return KeepTogether([Image(path, width=w * s, height=h * s), Spacer(1, 4), P(caption, CAP)])

def read(path): return open(os.path.join(ROOT, path)).read()

def make_footer(label):
    def f(canvas, doc):
        canvas.saveState(); canvas.setFont("Helvetica", 8.5); canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawString(0.8 * inch, 0.5 * inch, "%s | %s | %s" % (label, NAME, SID))
        canvas.drawRightString(A4[0] - 0.8 * inch, 0.5 * inch, "Page %d" % doc.page)
        canvas.restoreState()
    return f

def build(fname, label, story, title):
    doc = SimpleDocTemplate(os.path.join(OUT, fname), pagesize=A4, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                            topMargin=0.8 * inch, bottomMargin=0.8 * inch, title=title, author=NAME, subject=COURSE)
    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=make_footer(label))

# ---------------- verify the real output files before describing them ----------------
def load(n): return open(os.path.join(ROOT, "screenshots", n)).read()
def matrix_from(txt):
    runs = re.split(r"Run \d, adjacency matrix:\n", txt)[1:]
    return [[list(map(int, l.split())) for l in r.split("Node")[0].strip().split("\n")] for r in runs]
und, dirg = matrix_from(load("fig7_undirected.txt")), matrix_from(load("fig8_directed.txt"))
assert und[0] != und[1] and dirg[0] != dirg[1], "the two runs must differ"
for m in und: assert all(m[i][j] == m[j][i] for i in range(5) for j in range(5)) and all(m[i][i] == 0 for i in range(5)) and sum(map(sum, m)) == 12
for m in dirg: assert all(m[i][i] == 0 for i in range(5)) and sum(map(sum, m)) == 6
edges = [tuple(sorted(map(int, re.findall(r"(\d+) - (\d+)", l)[0]))) for l in load("fig6_graph.txt").split("\n") if l.startswith("Edge")]
assert len(edges) == 4 and len(set(edges)) == 4 and all(a != b for a, b in edges)
assert "FAIL" not in "".join(load(n) for n in ["fig2_gcd.txt", "fig3_prime.txt", "fig4_npr.txt", "fig5_ncr.txt"])

# =====================================================================
#                           PROJECT REPORT
# =====================================================================
R = []
R += [Spacer(1, 1.2 * inch), P(COURSE, CEN), Spacer(1, 6), P("Course Code: CSE106", CEN), Spacer(1, 40),
      P("Project Report", ParagraphStyle("t0", parent=CEN, fontSize=14)), Spacer(1, 10), P(PROJECT, TITLE), Spacer(1, 50)]
R += [table([["Name", NAME], ["Student ID", SID], ["Section", SECTION], ["Course Instructor", INSTR],
             ["Submission date", ph(args.date)]], [1.8 * inch, 4.6 * inch], header=False), PageBreak()]

# 2 Introduction
R += [P("1. Introduction", H1),
      P("In this project I built two small C libraries of my own, <b>numberTheory</b> and <b>graphTheory</b>, and "
        "tested them from a separate program, <font face='Courier'>main.c</font>, the same way we use "
        "<font face='Courier'>stdio.h</font> or <font face='Courier'>math.h</font>. Each library has a header file "
        "(<font face='Courier'>.h</font>) that lists the function prototypes and a source file (<font face='Courier'>.c</font>) "
        "that holds the function bodies. Only the C standard library is used."),
      P("<b>numberTheory</b> has four functions: <font face='Courier'>GCD</font>, <font face='Courier'>isPrime</font>, "
        "<font face='Courier'>nPr</font> and <font face='Courier'>nCr</font>. A real use is RSA encryption, which protects "
        "online banking and HTTPS. RSA needs very large primes and needs the GCD to check that two numbers have no common factor, "
        "so fast prime testing and the Euclidean algorithm sit at its heart. Counting functions such as nPr and nCr are also "
        "used to count possible passwords or lottery tickets."),
      P("<b>graphTheory</b> has three functions: <font face='Courier'>createGraph</font>, <font face='Courier'>createAdjacencyMatrix</font> "
        "and <font face='Courier'>printDegree</font>. A real use is testing software that works on networks. Routing programs, "
        "social-network software and map software can be tried on many random graphs before they meet real data, and the "
        "degree of a node tells how many connections it has."),
      P("2. File Structure", H1),
      P("All five files are kept in the <font face='Courier'>src</font> folder:"),
      table([["File", "Contents"],
             ["numberTheory.h", "Include guard, <font face='Courier'>#include &lt;stdbool.h&gt;</font>, and the prototypes of GCD, isPrime, nPr, nCr, each with a comment (purpose, parameters, return value, limits)."],
             ["numberTheory.c", "Bodies of the four number-theory functions. Includes its own header with double quotes. No <font face='Courier'>main</font>."],
             ["graphTheory.h", "Include guard and the prototypes of createGraph, createAdjacencyMatrix, printDegree, each with a comment."],
             ["graphTheory.c", "Bodies of the three graph functions plus two private helper functions (<font face='Courier'>freeRows</font>, <font face='Courier'>maxEdges</font>) that are not visible outside the file. No <font face='Courier'>main</font>."],
             ["main.c", "The test program for Part 3. It includes both headers, calls every function, prints the student ID first and compares each result with its expected answer. It is not part of either library."]],
            [1.5 * inch, 4.9 * inch]),
      Spacer(1, 6),
      P("To build, all three <font face='Courier'>.c</font> files are compiled and linked together:"),
      code("gcc -Wall -Wextra -o project main.c numberTheory.c graphTheory.c"),
      PageBreak()]

# 4 Function descriptions
def fdesc(name, proto, purpose, params, ret, limits, invalid, method):
    return [KeepTogether([P(name, H2), code(proto),
            table([["Purpose", purpose], ["Parameters", params], ["Return value", ret], ["Input limits", limits],
                   ["Invalid input", invalid], ["My method", method]], [1.2 * inch, 5.2 * inch], header=False), Spacer(1, 4)])]

R += [P("3. Function Descriptions", H1)]
R += fdesc("3.1 GCD", "long long GCD(long long a, long long b);",
           "Finds the greatest common divisor of a and b.", "a, b: the two numbers (long long).",
           "The greatest common divisor. GCD(0, 0) returns 0 by convention.", "0 &lt;= a, b &lt;= 10<super>18</super>",
           "If a or b is negative or above 10<super>18</super>, it returns -1 (my own choice, because Part 2 does not state a value).",
           "Iterative Euclidean algorithm: while b is not 0, replace (a, b) by (b, a mod b). When b becomes 0, a is the answer. "
           "It needs only about 90 steps even for numbers near 10<super>18</super>.")
R += [P("<b>Why the Euclidean algorithm is correct.</b> Write a = q&middot;b + r where r = a mod b. If d divides both a and b, "
        "then d divides a - q&middot;b = r, so d is a common divisor of b and r. In the other direction, if d divides both b and r, "
        "then d divides q&middot;b + r = a, so d is a common divisor of a and b. So the pairs (a, b) and (b, r) have exactly the "
        "same common divisors, and therefore gcd(a, b) = gcd(b, r). The remainder r is smaller than b and never negative, so the "
        "second number strictly decreases and must reach 0. Since every number divides 0, gcd(a, 0) = a, and that is the answer. "
        "If both inputs are 0, the loop never runs and 0 is returned, which is the stated convention.")]
R += fdesc("3.2 isPrime", "bool isPrime(long long n);", "Tests whether n is a prime number.", "n: the number to test (long long).",
           "true if n is prime, otherwise false.", "0 &lt;= n &lt;= 10<super>12</super>",
           "Any n &lt; 2 (including negative values) returns false. An n above 10<super>12</super> also returns false because it is not tested (my own choice).",
           "Trial division. Numbers below 2 are not prime; 2 and 3 are prime; multiples of 2 and 3 are not prime. Every other prime has the form 6k-1 or 6k+1, "
           "so I test only the divisors 5, 7, 11, 13, ... and stop when i&middot;i &gt; n. For n = 10<super>12</super> that is about 170,000 steps, "
           "far below one second (measured about 1 millisecond).")
R += fdesc("3.3 nPr", "long long nPr(int n, int r);", "Counts the permutations of r items taken from n items.",
           "n: total items; r: items chosen (both int).", "n!/(n-r)!, computed as n &middot; (n-1) &middot; ... &middot; (n-r+1).",
           "0 &lt;= r &lt;= n &lt;= 20", "Returns -1 if n or r is negative or n &gt; 20. Returns 0 if r &gt; n.",
           "Multiply only the r needed factors (no division, no full factorials). The largest answer is 20! = 2,432,902,008,176,640,000, which fits in a long long (max about 9.22 &times; 10<super>18</super>).")
R += fdesc("3.4 nCr", "long long nCr(int n, int r);", "Counts the combinations of r items taken from n items.",
           "n: total items; r: items chosen (both int).", "n!/(r!(n-r)!).",
           "0 &lt;= r &lt;= n &lt;= 60", "Returns -1 if n or r is negative or n &gt; 60. Returns 0 if r &gt; n.",
           "Multiplicative method. First replace r by n-r if that is smaller. Then for i = 1..r do <font face='Courier'>result = result * (n-r+i) / i</font>. "
           "After each step the result equals C(n-r+i, i), a whole number, so every division is exact. Full factorials are never built (21! already overflows a long long).")
R += fdesc("3.5 createGraph", "int **createGraph(int N, int E);", "Makes a random graph and returns its edge list.",
           "N: number of nodes; E: number of edges (both int).",
           "An E &times; 2 array: row i holds the two end nodes of edge i. NULL on invalid input or if memory runs out.",
           "1 &lt;= N &lt;= 100; 0 &lt;= E &lt;= N(N-1)/2", "Returns NULL; it never crashes.",
           "Allocate the E rows with malloc and a temporary N &times; N 'used' table with calloc. Pick random pairs (u, v) with rand() % N. Skip the pair if u == v or if the edge "
           "is already marked used; otherwise mark both (u,v) and (v,u), and store the edge. Repeat until E edges are stored, then free the table.")
R += fdesc("3.6 createAdjacencyMatrix", "int **createAdjacencyMatrix(int N, int E, int Directed);",
           "Makes a random graph as an adjacency matrix.",
           "N, E: as above; Directed: 1 for directed, 0 for undirected.",
           "An N &times; N matrix; entry [u][v] is 1 if there is an edge from u to v, otherwise 0. NULL on invalid input or if memory runs out.",
           "1 &lt;= N &lt;= 100; Directed is 0 or 1; 0 &lt;= E &lt;= N(N-1)/2 (undirected) or N(N-1) (directed)",
           "Returns NULL; it never crashes.",
           "Allocate N rows with calloc (so every entry starts at 0). Pick random (u, v); skip if u == v or matrix[u][v] is already 1. Otherwise set matrix[u][v] = 1 and, if the graph "
           "is undirected, also matrix[v][u] = 1. Because (u,v) is checked in the matrix, an undirected repeat in either order is also skipped.")
R += fdesc("3.7 printDegree", "void printDegree(int N, int **adjMatrix, int Directed);",
           "Prints the degree of every node, one line per node, in node order.",
           "N: number of nodes; adjMatrix: an N &times; N adjacency matrix; Directed: 0 or 1.",
           "Nothing (void).", "1 &lt;= N &lt;= 100; Directed is 0 or 1; adjMatrix not NULL",
           "Prints an error message and returns; it never crashes.",
           "For each node u: out-degree = sum of row u, in-degree = sum of column u. Undirected graphs print "
           "<font face='Courier'>Node u: degree = d</font> (the row sum). Directed graphs print "
           "<font face='Courier'>Node u: in-degree = a, out-degree = b</font>. The matrix returned by createAdjacencyMatrix is passed directly, with no copy.")
R += [PageBreak()]

# 5 Design decisions
R += [P("4. Design Decisions", H1),
      P("4.1 How the functions return 2D arrays", H2),
      P("A C function cannot return an array directly, and a normal local array such as <font face='Courier'>int m[5][5]</font> is destroyed when the "
        "function ends, so returning its address would be a bug. A fixed global array would not allow different sizes N. I therefore chose "
        "<b>dynamic memory</b>: the function allocates an array of <font face='Courier'>int *</font> pointers with <font face='Courier'>malloc</font>, then allocates "
        "each row (with <font face='Courier'>calloc</font> for the matrix so it starts as zeros), and returns the <font face='Courier'>int **</font>. "
        "Memory from <font face='Courier'>malloc</font> stays alive after the function returns, the size is decided at run time, and the user can still write "
        "<font face='Courier'>m[u][v]</font>. The same pointer is passed straight to <font face='Courier'>printDegree</font> with no copy. "
        "The price is that the user must free the memory: every row first, then the array itself (explained in the user manual). "
        "If any allocation fails, the function frees what it had already allocated and returns NULL, so nothing leaks."),
      P("4.2 How self-loops and repeated edges are prevented", H2),
      P("Edges are chosen one at a time. If the two random end nodes are equal, the pair is thrown away (no self-loop). Before accepting an edge, the "
        "function checks whether it already exists: <font face='Courier'>createAdjacencyMatrix</font> looks at <font face='Courier'>matrix[u][v]</font>, and "
        "<font face='Courier'>createGraph</font> looks at a temporary table in which both (u,v) and (v,u) are marked, so (u,v) and (v,u) count as the same edge. "
        "In a directed matrix only (u,v) is marked, so (v,u) is a different edge, as required. The loop runs until exactly E accepted edges exist. Because E is checked "
        "against the maximum number of possible edges first, there are always enough unused edges, so the loop always finishes. At the largest size (N = 100, E = 4950 or 9900) it ran in a few milliseconds."),
      P("4.3 How overflow is avoided", H2),
      P("A long long holds values up to about 9.22 &times; 10<super>18</super>. <b>nPr</b> multiplies only r factors, so the biggest result, 20!, is about 2.43 &times; 10<super>18</super> and fits. "
        "<b>nCr</b> uses the multiplicative method, which never builds 60!. The largest intermediate product, just before a division, is about 3.5 &times; 10<super>18</super> (when n = 60, r = 30), which still fits. "
        "<b>GCD</b> only uses remainders, which never get larger than the inputs. <b>isPrime</b> compares i&middot;i with n; since i stays near 10<super>6</super>, i&middot;i stays near 10<super>12</super>. "
        "Out-of-limit inputs are rejected first, so they cannot cause overflow."),
      P("4.4 Where the random number generator is seeded", H2),
      P("I seed it <b>once, in the user's program</b> (in main.c: <font face='Courier'>srand((unsigned)time(NULL));</font>), not inside the library. If the library seeded inside every call, "
        "two calls in the same second would get the same seed and would produce the same graph. When the user seeds once at the start, each later call continues the random sequence, so two calls "
        "in a row give different graphs (see Figures 7 and 8). It also lets the user choose <font face='Courier'>srand(42)</font> for repeatable graphs when debugging."),
      P("4.5 Other decisions", H2)]
R += bullets(["Part 2 gives no value for out-of-limit input to GCD, so GCD returns -1 (like nPr and nCr). isPrime returns false for n above 10<super>12</super>.",
              "The two private helpers in graphTheory.c are <font face='Courier'>static</font>, so they do not become part of the public library.",
              "Header comments follow the same pattern for every function: purpose, parameters, return value, limits.",
              "Library functions never read from the keyboard, and only printDegree prints."])
R += [Spacer(1, 10)]

# 6 Sample examples
R += [P("5. Sample Examples", H1),
      P("Every figure below is made from a real run of <font face='Courier'>main.c</font>: the code panel is the code of the tested functions taken from main.c, "
        "and the output panel is the program's real output. The student ID is the first line printed by the program. "
        "The expected answers were worked out by hand or with Python (<font face='Courier'>math.gcd</font>, <font face='Courier'>math.perm</font>, <font face='Courier'>math.comb</font>), not with my own library.")]
R += [figure("fig1_compile.png", "<b>Figure 1:</b> Compiling all three .c files with gcc -Wall -Wextra. <b>Expected:</b> no errors and no warnings (exit status 0).")]
R += [figure("fig2_gcd.png", "<b>Figure 2:</b> GCD test cases. <b>Expected (by hand):</b> 48 = 2<super>4</super>&middot;3 and 18 = 2&middot;3<super>2</super>, so the GCD is 6; "
         "every number divides 0, so GCD(0,7) = 7; GCD(0,0) = 0 by convention; gcd(a, a-k) = gcd(a, k), so GCD(10<super>18</super>, 10<super>18</super>-1000) = gcd(10<super>18</super>, 1000) = 1000; "
         "two consecutive numbers share no factor, so the last answer is 1.")]
R += [figure("fig3_prime.png", "<b>Figure 3:</b> isPrime test cases. <b>Expected:</b> 0, 1 and -7 are not prime; 97 is prime (no divisor among 2, 3, 5, 7); 91 = 7 &times; 13 is not prime; "
         "999999999989 (close to 10<super>12</super>) is prime, checked independently with Python trial division; 999999999999 is divisible by 3, so it is not prime.")]
R += [figure("fig4_npr.png", "<b>Figure 4:</b> nPr test cases. <b>Expected (by hand):</b> 5P0 = 1; 5P3 = 5&middot;4&middot;3 = 60; 10P4 = 10&middot;9&middot;8&middot;7 = 5040; "
         "20P20 = 20! = 2,432,902,008,176,640,000; 3P5 = 0 because r &gt; n; invalid inputs (n = -1, or n = 21 above the limit) give -1.")]
R += [figure("fig5_ncr.png", "<b>Figure 5:</b> nCr test cases. <b>Expected:</b> C(7,0) = C(7,7) = 1; C(5,2) = 10; C(10,3) = 120; "
         "C(60,30) = 118,264,581,564,861,424 (Python math.comb); C(4,6) = 0 because r &gt; n; invalid inputs (n = -3, n = 61) give -1.")]
R += [figure("fig6_graph.png", "<b>Figure 6:</b> createGraph(5, 4). <b>Expected:</b> exactly 4 edges, every node number between 0 and 4, no edge joins a node to itself, and no pair of nodes appears twice "
         "(I checked this on the printed output).")]
R += [figure("fig7_undirected.png", "<b>Figure 7:</b> Undirected graph, N = 5, E = 6, run twice. <b>Expected:</b> the matrix is symmetric with zeros on the diagonal; by the handshaking lemma the sum of all degrees equals 2E = 12 "
         "in both runs (the check line shows 12 = 12); the two runs give different graphs.")]
R += [figure("fig8_directed.png", "<b>Figure 8:</b> Directed graph, N = 5, E = 6, run twice. <b>Expected:</b> zeros on the diagonal; the sum of all in-degrees and the sum of all out-degrees each equal E = 6 "
         "(each edge leaves one node and enters one node); the two runs give different graphs.")]
R += [figure("fig9_invalid.png", "<b>Figure 9:</b> Invalid calls. <b>Expected:</b> createGraph(5, 11) is NULL because the maximum is 5&middot;4/2 = 10; the undirected matrix with E = 11 is NULL; the directed matrix with E = 21 is NULL "
         "because the maximum is 5&middot;4 = 20; N = 0 and Directed = 2 are NULL; printDegree with a NULL matrix prints an error message. The program does not crash.")]
R += [PageBreak()]

# 7 Code links
R += [P("6. Code Links", H1),
      P("Both links open without logging in."),
      table([["File", "Public link"],
             ["numberTheory.c", ph(args.link_nt)], ["graphTheory.c", ph(args.link_gt)]], [1.5 * inch, 4.9 * inch]),
      Spacer(1, 8),
      P("The code at these links is the same code that produced the screenshots in Section 5."),
      P("7. Discussion", H1),
      P("<b>Problems and how I solved them.</b>"),
      ]
R += bullets([
    "<b>Overflow in nCr.</b> The first idea, n! / (r! (n-r)!), fails because 21! is already larger than a long long. I used the multiplicative method with the smaller of r and n-r, "
    "where every intermediate result is itself a binomial coefficient and each division is exact. I compared all 2,122 valid nPr and nCr inputs with Python's math.perm and math.comb and found no difference.",
    "<b>Random numbers.</b> I first thought about seeding inside the library, but then two calls within the same second would give the same graph. Seeding once in the user's program solved it.",
    "<b>Avoiding repeated edges.</b> Checking the new edge against all earlier edges is slow and long. A table that marks chosen edges makes each check one step. "
    "For the undirected edge list I mark both (u,v) and (v,u).",
    "<b>Memory.</b> Many things can go wrong with malloc'd 2D arrays. I made every function free its partial work if an allocation fails, and I ran the tests with gcc's AddressSanitizer to confirm there were no leaks or invalid memory accesses.",
    "<b>Speed.</b> Trial division up to the square root is fast enough because 10<super>12</super> has a square root of only 10<super>6</super>; testing only 6k&plusmn;1 divisors cuts the work to a third."])
R += [P("<b>What I learned.</b> I learned how to split a program into header, source and test files and how the include guard and the linking step work. "
        "I also learned that a correct formula is not enough: the order of the operations decides whether a value overflows. "
        "The handshaking lemma and the in-degree/out-degree sums gave me a simple way to check random output that has no single correct answer.")]

build("%s_CSE106_Report.pdf" % SID, "CSE106 Project Report", R, "CSE106 Project Report - " + PROJECT)

# =====================================================================
#                             USER MANUAL
# =====================================================================
exo = open(os.path.join(ROOT, "examples")) if False else None
def ex_src(n): return read("examples/" + n)
outs = {}
cur = None
for line in open(os.path.join(ROOT, "examples", "example_outputs.txt")):
    m = re.match(r"=== (\S+) ===", line)
    if m: cur = m.group(1); outs[cur] = ""
    elif cur: outs[cur] += line
def ex_out(k): return outs[k].rstrip("\n")

U = []
U += [Spacer(1, 1.2 * inch), P(COURSE, CEN), Spacer(1, 40), P("User Manual", ParagraphStyle("t1", parent=CEN, fontSize=14)), Spacer(1, 10),
      P("numberTheory and graphTheory<br/>Custom C Header Files", TITLE), Spacer(1, 40),
      table([["Author", NAME], ["Student ID", SID], ["Section", SECTION], ["Course Instructor", INSTR]], [1.8 * inch, 4.6 * inch], header=False),
      Spacer(1, 16), P("This manual is for a programmer who has never seen the code. After reading it you can use both libraries in your own program.", CEN), PageBreak()]

U += [P("1. What Is Included", H1),
      table([["File", "What it offers"],
             ["numberTheory.h", "Header: prototypes of GCD, isPrime, nPr, nCr."],
             ["numberTheory.c", "Source: the code of those four functions."],
             ["graphTheory.h", "Header: prototypes of createGraph, createAdjacencyMatrix, printDegree."],
             ["graphTheory.c", "Source: the code of those three functions."]], [1.5 * inch, 4.9 * inch]),
      Spacer(1, 8),
      table([["Function", "What it does"],
             ["GCD(a, b)", "Greatest common divisor (Euclidean algorithm)."],
             ["isPrime(n)", "Tells whether n is prime."],
             ["nPr(n, r)", "Number of permutations of r items from n."],
             ["nCr(n, r)", "Number of combinations of r items from n."],
             ["createGraph(N, E)", "Random graph as an edge list (E &times; 2 array)."],
             ["createAdjacencyMatrix(N, E, Directed)", "Random graph as an N &times; N adjacency matrix."],
             ["printDegree(N, adjMatrix, Directed)", "Prints the degree of every node."]], [2.6 * inch, 3.8 * inch]),
      P("The libraries use only the C standard library. You can use one library or both; they do not depend on each other.", BODY),

      P("2. Setup", H1),
      P("<b>Step 1.</b> Put the four library files (<font face='Courier'>numberTheory.h</font>, <font face='Courier'>numberTheory.c</font>, <font face='Courier'>graphTheory.h</font>, "
        "<font face='Courier'>graphTheory.c</font>) in the <b>same folder</b> as your own program (for example <font face='Courier'>myprogram.c</font>)."),
      P("<b>Step 2.</b> At the top of your program include the headers you need, with <b>double quotes</b> (not angle brackets, because they are your own files):"),
      code('#include <stdio.h>\n#include "numberTheory.h"   /* GCD, isPrime, nPr, nCr */\n#include "graphTheory.h"    /* createGraph, createAdjacencyMatrix, printDegree */'),
      P("If you use the graph functions you also need <font face='Courier'>&lt;stdlib.h&gt;</font> (for srand and free) and <font face='Courier'>&lt;time.h&gt;</font> (for time)."),

      P("3. Compiling", H1),
      P("<b>Command line (Linux, macOS, or Windows with MinGW/gcc).</b> Open a terminal in the folder and list <b>your program and every library .c file you use</b>:"),
      code("gcc -Wall -o myprogram myprogram.c numberTheory.c graphTheory.c"),
      P("Run it with <font face='Courier'>./myprogram</font> (Linux/macOS) or <font face='Courier'>myprogram.exe</font> (Windows). "
        "If you use only the number-theory library, compile only <font face='Courier'>myprogram.c numberTheory.c</font>; for only the graph library, <font face='Courier'>myprogram.c graphTheory.c</font>. "
        "The headers (<font face='Courier'>.h</font> files) are <b>not</b> listed in the command; <font face='Courier'>#include</font> finds them. "
        "<font face='Courier'>-Wall</font> turns on warnings; the libraries compile with no warnings."),
      P("<b>Code::Blocks / Dev-C++ (IDE).</b> 1) Create a new Console Application (C) project. 2) Copy the four library files into the project folder. "
        "3) Add them to the project (Code::Blocks: <i>Project &rarr; Add files...</i>; Dev-C++: <i>Project &rarr; Add to Project</i>), together with your own .c file. "
        "4) Make sure compiler warnings are on (<font face='Courier'>-Wall</font>), then press Build and Run. All .c files of the project are compiled and linked together automatically."),
      P("<b>The test program of this project</b> is built the same way:"),
      code("gcc -Wall -Wextra -o project main.c numberTheory.c graphTheory.c\n./project            # run every test\n./project gcd        # or one test: gcd, prime, npr, ncr, graph, undirected, directed, invalid"),
      PageBreak()]

U += [P("4. Function Reference", H1)]

def ref(title, call, params, ret, limits, invalid, example_files, out_key):
    items = [P(title, H2), code(call),
             table([["Parameters", params], ["Return value", ret], ["Input limits", limits], ["Invalid input", invalid]], [1.2 * inch, 5.2 * inch], header=False),
             P("<b>Example</b> (file <font face='Courier'>%s</font>):" % example_files, H3), code(ex_src(example_files)),
             P("<b>Output:</b>", H3), code(ex_out(out_key))]
    return [KeepTogether(items)]

U += ref("4.1 GCD", "long long GCD(long long a, long long b);", "a, b: the two numbers.", "Their greatest common divisor. GCD(0, 0) = 0.",
         "0 &lt;= a, b &lt;= 10<super>18</super>", "Returns -1.", "ex_gcd.c", "ex_gcd")
U += ref("4.2 isPrime", "bool isPrime(long long n);", "n: the number to test.", "true if n is prime, otherwise false (no need to print 'true'; use it in an if).",
         "0 &lt;= n &lt;= 10<super>12</super>", "Any n &lt; 2 (also negative) gives false; n above 10<super>12</super> gives false (not tested).", "ex_isprime.c", "ex_isprime")
U += ref("4.3 nPr and 4.4 nCr", "long long nPr(int n, int r);\nlong long nCr(int n, int r);", "n: total items; r: items chosen.",
         "nPr = n!/(n-r)!; nCr = n!/(r!(n-r)!).", "nPr: 0 &lt;= r &lt;= n &lt;= 20; nCr: 0 &lt;= r &lt;= n &lt;= 60",
         "Returns 0 if r &gt; n. Returns -1 if n or r is negative, or n is above its limit.", "ex_npr_ncr.c", "ex_npr_ncr")
U += ref("4.5 createGraph", "int **createGraph(int N, int E);", "N: number of nodes; E: number of edges.",
         "An E &times; 2 array: row i holds the two end nodes of edge i. The edges are random, with no self-loops and no repeats ((u,v) and (v,u) are the same edge). Nodes are 0 to N-1.",
         "1 &lt;= N &lt;= 100; 0 &lt;= E &lt;= N(N-1)/2", "Returns NULL (always check for it).", "ex_creategraph.c", "ex_creategraph")
U += [P("Because the edges are random, your output will differ from the one above.")]
U += ref("4.6 createAdjacencyMatrix and 4.7 printDegree",
         "int **createAdjacencyMatrix(int N, int E, int Directed);\nvoid   printDegree(int N, int **adjMatrix, int Directed);",
         "N, E: as above. Directed: 1 for a directed graph, 0 for undirected. printDegree takes the matrix and the same N and Directed.",
         "createAdjacencyMatrix returns an N &times; N matrix: entry [u][v] is 1 if there is an edge from u to v, otherwise 0 (symmetric if undirected). "
         "printDegree returns nothing; it prints one line per node: <font face='Courier'>Node 0: degree = 2</font> (undirected) or "
         "<font face='Courier'>Node 0: in-degree = 1, out-degree = 2</font> (directed).",
         "1 &lt;= N &lt;= 100; Directed is 0 or 1; 0 &lt;= E &lt;= N(N-1)/2 (undirected) or N(N-1) (directed)",
         "createAdjacencyMatrix returns NULL. printDegree prints an error message and does nothing else.", "ex_matrix_degree.c", "ex_matrix_degree")
U += [P("Pass the matrix straight to printDegree; no copy is needed. Use the same Directed value for both calls.")]
U += [PageBreak()]

U += [P("5. Important Notes", H1),
      P("5.1 Always pass <font face='Courier'>Directed</font>", H2),
      P("<font face='Courier'>createAdjacencyMatrix</font> and <font face='Courier'>printDegree</font> both need the <font face='Courier'>Directed</font> argument (0 or 1). It has no default value; leaving it out is a compile error. "
        "Give <b>both</b> functions the same value; otherwise the printed degrees do not match the graph (for example, a directed matrix printed as undirected shows only out-degrees)."),
      P("5.2 Freeing the memory the functions return", H2),
      P("<font face='Courier'>createGraph</font> and <font face='Courier'>createAdjacencyMatrix</font> allocate memory with malloc/calloc. When you are done with the result, "
        "<b>free every row first, then free the array itself</b>. Do not free the array first (you would lose the row pointers). Do not use the result after freeing it."),
      code("/* edge list: E rows */\nfor (i = 0; i < E; i++)\n    free(edges[i]);\nfree(edges);\n\n/* adjacency matrix: N rows */\nfor (i = 0; i < N; i++)\n    free(matrix[i]);\nfree(matrix);"),
      P("If a function returned NULL there is nothing to free. For createGraph with E = 0, the returned array has no rows, so only <font face='Courier'>free(edges)</font> is needed (the loop runs zero times)."),
      P("5.3 How random numbers are seeded", H2),
      P("The libraries <b>never call srand</b>. You seed the random generator <b>once</b>, at the start of <font face='Courier'>main</font>:"),
      code("srand((unsigned)time(NULL));   /* needs <stdlib.h> and <time.h> */"),
      P("Why: if the library re-seeded in every call, two calls within the same second would get the same seed and would return the same graph. Seeding once means each call continues the sequence, so two calls in a row give different graphs. "
        "If you forget to seed, the generator starts from the same default value on every run, so your program prints the same graphs each time it runs. "
        "To get repeatable graphs on purpose (for debugging), use a fixed number such as <font face='Courier'>srand(42);</font>. "
        "Note: two separate runs of the program started within the same second also get the same time value, so they can print the same graph."),

      P("6. Troubleshooting", H1),
      P("The messages below were produced by a real compiler (gcc 13); the exact wording of your compiler may differ a little.", BODY)]

def trouble(title, msg, cause, fix):
    return [P(title, H3), code(msg), P("<b>Cause:</b> " + cause), P("<b>Fix:</b> " + fix)]
U += trouble("6.1 'undefined reference to `GCD`'",
             "/usr/bin/ld: ex_gcd.c:(.text+0x13): undefined reference to `GCD'\ncollect2: error: ld returned 1 exit status",
             "You compiled your program but did not give the compiler the library's .c file, so the linker cannot find the function body.",
             "Add the source file to the command: <font face='Courier'>gcc -Wall -o myprogram myprogram.c numberTheory.c</font> (in an IDE, add the .c file to the project).")
U += trouble("6.2 'fatal error: numberTheory.h: No such file or directory'",
             'ex_gcd.c:2:10: fatal error: numberTheory.h: No such file or directory\n    2 | #include "numberTheory.h"\ncompilation terminated.',
             "The header is not in the same folder as your program, or the file name is spelled differently.",
             "Copy the .h and .c files into your program's folder, or add the folder to the search path with <font face='Courier'>-I</font> (for example <font face='Courier'>gcc -I../mylibs ...</font>). Check the spelling.")
U += trouble("6.3 'implicit declaration of function gcd'",
             "lc.c:6:36: warning: implicit declaration of function 'gcd' [-Wimplicit-function-declaration]",
             "Function names are case-sensitive. The function is <font face='Courier'>GCD</font>, not <font face='Courier'>gcd</font> (also check <font face='Courier'>isPrime</font>, <font face='Courier'>nPr</font>, <font face='Courier'>nCr</font>, <font face='Courier'>createGraph</font>). "
             "It can also mean you forgot the #include line.",
             "Use the exact names from Section 4 and include the right header.")
U += trouble("6.4 'too few arguments to function createAdjacencyMatrix'",
             "fa.c:12:9: error: too few arguments to function 'createAdjacencyMatrix'\n   12 |     m = createAdjacencyMatrix(N, E);",
             "The third argument, Directed, was left out.", "Always pass it: <font face='Courier'>createAdjacencyMatrix(N, E, 0)</font> or <font face='Courier'>createAdjacencyMatrix(N, E, 1)</font>.")
U += trouble("6.5 'multiple definition of `main`' (or of a library function)",
             "main.c:(.text+0xb86): multiple definition of `main'; ex_gcd.c:(.text+0x0): first defined here",
             "Two .c files each contain a main function, or the same library .c file was listed twice. A program may have only one main.",
             "Compile only one file with a main function, and list each library .c file once.")
U += trouble("6.6 The program crashes or prints nothing for the graph functions",
             "(segmentation fault)",
             "The function returned NULL because an input was outside the limits (for example E too large), and the program used the NULL result anyway.",
             "Always test <font face='Courier'>if (result == NULL)</font> before using the result, and check N and E against the limits in Section 4.")

build("%s_CSE106_UserManual.pdf" % SID, "CSE106 User Manual", U, "CSE106 User Manual - numberTheory and graphTheory")
print("built")
