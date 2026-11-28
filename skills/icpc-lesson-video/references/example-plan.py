"""Single source of truth for Session #5 edit: cuts, trim start, parts and their timings.

Session: Level 0 · Session #5: Ad-Hoc & Prefix Sums (التقنيات الخاصة: المجموع التراكمي ومصفوفة الفروق)
Instructor: Eng. Ahmed Waleed / ICPC HUE
All times in `KEEP` and `PARTS[*]["start"]` are seconds in the ORIGINAL recording.
`final_time()` maps them onto the edited timeline (before title cards are inserted).
"""

SRC = "session5_raw.mp4"
OUTPUT_NAME = "session5_final.mp4"
CROP = "crop=960:540:0:90"   # isolates 16:9 screen share, removes Google Meet sidebar & black bars
TRIM_START = 72.0            # cuts pre-session audio test/waiting (whiteboard opens at 72s)
END = 8820.0                 # cuts ~2.5 minutes of post-session admin/contest announcement

# Session metadata for opening overview & title screens
SESSION_EYEBROW = "ICPC HUE 2027 · Session #5"
SESSION_TITLE_LINES = ["Ad-Hoc Techniques", "in C++"]

# Dead air and long pauses (>7.5s) removed (original seconds).
CUTS = [
    (286.84, 311.29),
    (542.51, 551.26),
    (615.87, 631.72),
    (1220.39, 1230.68),
    (1234.78, 1243.03),
    (1411.74, 1422.80),
    (1507.01, 1517.62),
    (1520.42, 1528.21),
    (1850.09, 1860.29),
    (1944.37, 1955.98),
    (2041.83, 2053.37),
    (2111.65, 2157.65),
    (2224.51, 2235.56),
    (2335.08, 2356.93),
    (2512.43, 2522.24),
    (2580.23, 2590.75),
    (3196.60, 3217.35),
    (3511.74, 3531.59),
    (4220.44, 4237.51),
    (4238.60, 4247.94),
    (4301.09, 4309.47),
    (4795.64, 4803.67),
    (5451.58, 5464.41),
    (5627.15, 5637.76),
    (5637.77, 5651.97),
    (5688.94, 5699.60),
    (5705.47, 5713.51),
    (5833.71, 5842.87),
    (6003.85, 6013.33),
    (6014.73, 6027.73),
    (6415.85, 6424.15),
    (6446.05, 6454.83),
    (6598.21, 6606.58),
    (6921.82, 6931.57),
    (6940.22, 6949.66),
    (7020.87, 7040.40),
    (7042.66, 7052.78),
    (7058.19, 7066.48),
    (7345.25, 7353.90),
    (7384.69, 7392.22),
    (7454.19, 7462.85),
    (7462.87, 7474.70),
    (8329.57, 8337.37),
    (8481.48, 8491.90),
    (8497.23, 8505.91),
]

PARTS = [
    dict(en="Functions Review & Whiteboard", ar="مراجعة الدوال واللوح التفاعلي", sub="Parameter Passing · Return Types · Call Stack", start=TRIM_START),
    dict(en="Pass by Value vs Reference", ar="التمرير بالقيمة مقابل المرجع", sub="Swap Implementation · Memory Addressing · Side Effects", start=1455.0),
    dict(en="Functions Challenge & Scope", ar="تحديات الدوال ونطاق المتغيرات", sub="Boolean Returns · Power Function · Global vs Local", start=2055.0),
    dict(en="Introduction to Prefix Sums", ar="مقدمة في المجموع التراكمي", sub="Subarray Sum from 0 to K · Brute Force Bottlenecks", start=2550.0),
    dict(en="Problem A: Range Sum Queries", ar="مسألة استعلامات المجموع", sub="Static Range Queries · O(1) Solution Concept · Constraints", start=3450.0),
    dict(en="Prefix Sum Implementation", ar="بناء مصفوفة المجموع التراكمي", sub="1-Based Indexing · Cumulative Formula · Base Case", start=4310.0),
    dict(en="Handling 64-Bit Overflows", ar="معالجة الأعداد الكبيرة والفيض", sub="long long Types · Query Bounds · Cumulative Subtraction", start=5400.0),
    dict(en="Problem C: Range Add Updates", ar="مسألة إضافة المدى والتحديث", sub="Single Updates · Difference Concept · Naive O(N) Issues", start=5950.0),
    dict(en="Difference Array & Partial Sum", ar="مصفوفة الفروق والمجموع الجزئي", sub="L to R Range Add · Marker Trick · Boundary Handling", start=7100.0),
    dict(en="Reconstructing Arrays & Summary", ar="استعادة المصفوفة وخلاصة التقنيات", sub="Prefix Sum over Differences · Time Complexity · Recap", start=8250.0),
]

CARD_SECONDS = 3.6          # length of each part title card
HEAD_SECONDS = 7.0          # lower-third window at the start of each part
AGENDA_SECONDS = 10.0


def keep_pieces():
    """Kept (start, end) pieces of the original between TRIM_START and END."""
    pieces, cur = [], TRIM_START
    for a, b in sorted(CUTS):
        if b <= TRIM_START:
            continue
        if a > cur:
            pieces.append((cur, min(a, END)))
        cur = max(cur, b)
    if cur < END:
        pieces.append((cur, END))
    return [(a, b) for a, b in pieces if b - a > 0.05]


def final_time(t):
    """Original second -> second on the edited timeline (cards not counted)."""
    acc = 0.0
    for a, b in keep_pieces():
        if t <= a:
            return acc
        if t < b:
            return acc + (t - a)
        acc += b - a
    return acc


def part_ranges():
    """[(index, original_start, original_end, final_start, final_end)]."""
    out = []
    for i, p in enumerate(PARTS):
        s = p["start"]
        e = PARTS[i + 1]["start"] if i + 1 < len(PARTS) else END
        out.append((i, s, e, final_time(s), final_time(e)))
    return out


def format_time(sec):
    sec = int(round(sec))
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def mmss(sec):
    return format_time(sec)


if __name__ == "__main__":
    total = sum(b - a for a, b in keep_pieces())
    print(f"lesson length (no cards): {format_time(total)} ({total:.1f}s)")
    for i, s, e, fs, fe in part_ranges():
        print(f"{i + 1:02d} {PARTS[i]['en']:<32} orig {format_time(s):>8}-{format_time(e):>8}  final {format_time(fs):>8}-{format_time(fe):>8}")
