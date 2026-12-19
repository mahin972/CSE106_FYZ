# Custom C Header Files for Number Theory and Graph Theory

**Course:** CSE106 Discrete Mathematics  
**Instructor:** Puja Chakraborty  
**Author:** Md.Shahorial Al Mahin | **Student ID:** 2026-260-2-202 | **Section:** 12

Two small C libraries written from scratch and used from a separate test program, the same way
`stdio.h` or `math.h` are used. Only the C standard library is used.

| Library | Functions | Real-world use |
|---|---|---|
| `numberTheory` | `GCD`, `isPrime`, `nPr`, `nCr` | RSA encryption (primes and GCD), counting passwords and lottery odds |
| `graphTheory` | `createGraph`, `createAdjacencyMatrix`, `printDegree` | Generating random test graphs for routing, social-network and map software |

## Folder structure

```
.
├── src/                    the five C files
│   ├── numberTheory.h      prototypes: GCD, isPrime, nPr, nCr
│   ├── numberTheory.c      function bodies
│   ├── graphTheory.h       prototypes: createGraph, createAdjacencyMatrix, printDegree
│   ├── graphTheory.c       function bodies
│   └── main.c              test program (not part of either library)
├── examples/               small usage examples used in the user manual
├── tests/                  extra verification (optional)
├── screenshots/            report figures + the raw text output of each run
├── submission/             the two PDFs to upload
│   ├── 2026-260-2-202_CSE106_Report.pdf
│   └── 2026-260-2-202_CSE106_UserManual.pdf
├── docs_src/build_docs.py  script that builds the two PDFs
├── Makefile
└── README.md
```

## Compile and run

You need `gcc`. The code compiles with no warnings under `-Wall -Wextra` (also `-std=c99 -pedantic`).

**Linux / macOS / Windows (MinGW) terminal, from the project folder:**

```bash
gcc -Wall -Wextra -o project src/main.c src/numberTheory.c src/graphTheory.c
./project                # run every test   (Windows: project.exe)
./project gcd            # or one test: gcd | prime | npr | ncr | graph | undirected | directed | invalid
```

Or with make: `make` then `make run`.

**IDE (Code::Blocks / Dev-C++):** create a C console project, add all five files in `src/`, turn on `-Wall`, then Build and Run.

## Using the libraries in your own program

1. Copy `numberTheory.h/.c` and/or `graphTheory.h/.c` next to your program.
2. `#include "numberTheory.h"` and/or `#include "graphTheory.h"` (double quotes).
3. Compile **all** `.c` files together: `gcc -Wall -o myprogram myprogram.c numberTheory.c graphTheory.c`

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "numberTheory.h"
#include "graphTheory.h"

int main(void)
{
    int i, **m;
    srand((unsigned)time(NULL));                 /* seed ONCE, in your program */

    printf("%lld\n", GCD(84, 36));               /* 12 */
    printf("%d\n", isPrime(29));                 /* 1 (true) */
    printf("%lld %lld\n", nPr(6, 2), nCr(6, 2)); /* 30 15 */

    m = createAdjacencyMatrix(4, 3, 0);          /* N, E, Directed (always pass it) */
    if (m != NULL) {
        printDegree(4, m, 0);
        for (i = 0; i < 4; i++) free(m[i]);      /* free every row, then the array */
        free(m);
    }
    return 0;
}
```

Full details (every function, limits, invalid input, freeing memory, seeding, troubleshooting) are in the
user manual: `submission/2026-260-2-202_CSE106_UserManual.pdf`.

## Function summary

| Function | Returns | Limits | Invalid input |
|---|---|---|---|
| `long long GCD(long long a, long long b)` | gcd (Euclidean algorithm), `GCD(0,0)=0` | 0 ≤ a,b ≤ 10¹⁸ | -1 |
| `bool isPrime(long long n)` | true/false | 0 ≤ n ≤ 10¹² | false for n < 2 or above limit |
| `long long nPr(int n, int r)` | permutations | 0 ≤ r ≤ n ≤ 20 | 0 if r > n; -1 if negative or n above limit |
| `long long nCr(int n, int r)` | combinations | 0 ≤ r ≤ n ≤ 60 | 0 if r > n; -1 if negative or n above limit |
| `int **createGraph(int N, int E)` | E×2 random edge list | 1 ≤ N ≤ 100, 0 ≤ E ≤ N(N-1)/2 | NULL |
| `int **createAdjacencyMatrix(int N, int E, int Directed)` | N×N random matrix | as above; E ≤ N(N-1) if directed | NULL |
| `void printDegree(int N, int **adjMatrix, int Directed)` | prints degrees | 1 ≤ N ≤ 100 | prints an error message |

Random edges never contain self-loops or repeated edges, so a graph always has exactly E distinct edges.
The libraries never call `srand`; the user's program seeds once (see the manual for why).

## Tests

`src/main.c` runs at least three tests per function and prints the student ID first. Each number-theory test shows
the expected answer (worked out by hand or with Python's `math` module) next to the program's output and `PASS`/`FAIL`.
The graph tests check the handshaking lemma (undirected: sum of degrees = 2E) and the in/out-degree sums
(directed: each = E), run twice to show that two graphs differ, and include invalid calls.

The figures in `screenshots/` are produced by `screenshots/make_screenshots.py` from the real code in `src/main.c`
and the real program output (the raw output of each run is saved as `figN_*.txt`).
To make them again: `cd screenshots && python3 make_screenshots.py` (needs `pip install pillow pygments`).
You can also take ordinary terminal screenshots of the same commands.

**Optional extra checks** (compares all valid nPr/nCr inputs with Python, isPrime with a sieve, largest graphs):

```bash
cd tests
python3 gen_expected.py
gcc -Wall -Wextra -g -fsanitize=address,undefined -I../src -o extra_checks extra_checks.c ../src/numberTheory.c ../src/graphTheory.c
./extra_checks
```

## Rebuilding the PDFs

```bash
pip install reportlab
cd docs_src
python3 build_docs.py --date "20 December 2026" \
  --link-nt "https://github.com/<username>/<repo>/blob/main/src/numberTheory.c" \
  --link-gt "https://github.com/<username>/<repo>/blob/main/src/graphTheory.c"
```

## Code links (for the report)

- numberTheory.c: `[paste public link here after uploading]`
- graphTheory.c: `[paste public link here after uploading]`
