"""Single source of truth for an ICPC HUE lesson edit: crop, cuts, parts & titles.

Copy this template into a fresh folder per session (e.g., vids/session06_topic/).
All times in `TRIM_START`, `END`, `CUTS`, and `PARTS[*]["start"]` are seconds
in the ORIGINAL recording. `final_time()` maps them onto the edited timeline.
"""

SRC = "session_raw.mp4"
OUTPUT_NAME = "session_final.mp4"

# Google Meet recordings with a right participant sidebar put the 16:9 screen share
# at 960x540 offset (0, 90) inside 1280x720. Set to None if recording is full-frame 16:9.
CROP = "crop=960:540:0:90"

TRIM_START = 60.0    # Snap to end of intro silence (ffmpeg silencedetect)
END = 3600.0         # Trim post-session chatter / admin announcements

# Opening Session Overview card metadata (rendered dynamically by gen_overlays.py)
SESSION_EYEBROW = "ICPC HUE 2027 · Session #6"
SESSION_TITLE_LINES = ["Topic Name", "in C++"]

# Dead air (>7.5s), audio checks, and tech hiccups to cut (original seconds)
CUTS = [
    # (start_sec, end_sec),
]

# Moments to blur (original seconds): full Meet window, participant list, private chat. Run findmeet.py.
BLUR = [
    # (start_sec, end_sec),
]

# Chapter parts: English title, pure Arabic title (Noto Kufi Arabic), 1-line subtitle, start second
PARTS = [
    dict(
        en="Introduction & Setup",
        ar="المقدمة والإعداد",
        sub="Goals · Overview · Warm-up",
        start=60.0,
    ),
    dict(
        en="Core Concept",
        ar="المفهوم الأساسي",
        sub="Intuition · Walkthrough · Complexity",
        start=1200.0,
    ),
    dict(
        en="Live Coding & Summary",
        ar="التطبيق العملي والملخص",
        sub="Implementation · Edge Cases · Recap",
        start=2400.0,
    ),
]

CARD_SECONDS = 3.6    # Length of each part title card
HEAD_SECONDS = 7.0    # Lower-third overlay window at start of each part
AGENDA_SECONDS = 10.0 # Opening Session Overview card duration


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
    """Original second -> second on the edited timeline (before title cards)."""
    acc = 0.0
    for a, b in keep_pieces():
        if t <= a:
            return acc
        if t < b:
            return acc + (t - a)
        acc += b - a
    return acc


def part_ranges():
    """[(index, orig_start, orig_end, final_start, final_end)]."""
    out = []
    for i, p in enumerate(PARTS):
        s = p["start"]
        e = PARTS[i + 1]["start"] if i + 1 < len(PARTS) else END
        out.append((i, s, e, final_time(s), final_time(e)))
    return out


def format_time(sec):
    """YouTube chapter timestamp format: MM:SS under 1h, H:MM:SS at 1h+."""
    sec = int(round(sec))
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


def mmss(sec):
    return format_time(sec)


if __name__ == "__main__":
    total = sum(b - a for a, b in keep_pieces())
    cards_total = AGENDA_SECONDS + len(PARTS) * CARD_SECONDS
    print(f"Lesson length (no cards): {format_time(total)} ({total:.1f}s)")
    print(f"Final length (w/ cards):  {format_time(total + cards_total)} ({total + cards_total:.1f}s)")
    for i, s, e, fs, fe in part_ranges():
        t_yt = fs + AGENDA_SECONDS + i * CARD_SECONDS
        print(f"{i + 1:02d} {PARTS[i]['en']:<32} yt {format_time(t_yt):>8}  orig {format_time(s):>8}-{format_time(e):>8}")
