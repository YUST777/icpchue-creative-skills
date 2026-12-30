"""Assemble the final chaptered 1080p lesson video by chunked parallel encoding + lossless concat.

Usage:
    python3 assemble.py                  # full render -> out/<OUTPUT_NAME> + out/chapters.txt
    python3 assemble.py --only-part 1    # fast review render of Part 1 -> out/review_part1.mp4
"""
import concurrent.futures
import os
import subprocess
import sys
from pathlib import Path

import plan

HERE = Path(__file__).parent
SRC = HERE / plan.SRC
CLEAN = HERE / "audio" / "clean.wav"
CARDS = HERE / "out" / "cards.mp4"
LOWERS = HERE / "out" / "lowers.webm"
WORK = HERE / "out" / "work"
FPS = 30
BLUE = "0x1F65A4"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-g", str(FPS * 2), "-keyint_min", str(FPS), "-sc_threshold", "0", "-an"]


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def frames(sec):
    return max(1, int(round(sec * FPS)))


def part_pieces(i):
    """Kept (a, b) pieces of the original recording that fall inside part i."""
    _, ps, pe, _, _ = plan.part_ranges()[i]
    out = []
    for a, b in plan.keep_pieces():
        lo, hi = max(a, ps), min(b, pe)
        if hi - lo > 0.05:
            out.append((lo, hi))
    return out


def build_segments(only_part=None):
    """Ordered list of video/audio segments with exact frame counts."""
    segs = []
    if only_part is None:
        segs.append(dict(kind="card", src_t=0.0, n=frames(plan.AGENDA_SECONDS), tag="agenda"))
    indices = [only_part] if only_part is not None else range(len(plan.PARTS))
    for i in indices:
        segs.append(dict(
            kind="card",
            src_t=plan.AGENDA_SECONDS + i * plan.CARD_SECONDS,
            n=frames(plan.CARD_SECONDS),
            tag=f"card{i}",
            part=i,
        ))
        pcs = part_pieces(i)
        ns = [frames(b - a) for a, b in pcs]
        total = sum(ns)
        n_head = frames(plan.HEAD_SECONDS)
        elapsed = 0
        for (a, _b), n in zip(pcs, ns):
            if elapsed < n_head < elapsed + n:
                cut = n_head - elapsed
                sub = [(0, cut), (cut, n)]
            else:
                sub = [(0, n)]
            for x, y in sub:
                g0, g1 = elapsed + x, elapsed + y
                segs.append(dict(
                    kind="vid", src_t=a + x / FPS, n=y - x, tag=f"p{i}_{g0}", part=i, g0=g0,
                    fade_in=(g0 == 0), fade_out=(g1 == total),
                    overlay=(g0 < n_head), part_frames=total,
                ))
            elapsed += n
    return segs


def _video_filter():
    crop = getattr(plan, "CROP", None)
    if crop:
        return f"fps={FPS},{crop},scale=1920:1080:flags=lanczos,format=yuv420p"
    return f"fps={FPS},scale=1920:1080:flags=lanczos,format=yuv420p"


def _blur_filter(src_t, dur):
    """Blur the plan.BLUR (original seconds) windows that fall inside this segment; overlays stay sharp."""
    spans = [(max(0.0, a - src_t), min(dur, b - src_t)) for a, b in getattr(plan, "BLUR", [])]
    on = "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in spans if y > x)
    return f",gblur=sigma=40:steps=3:enable='{on}'" if on else ""


def encode_one(k, s, n_total):
    done = WORK / f"{k:03d}_{s['tag']}.mp4"
    if done.exists():
        return k, done
    out = done.with_suffix(".part.mp4")  # renamed only when complete, so a killed render never leaves a reusable half piece
    if s["kind"] == "card":
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{s['src_t']:.4f}", "-i", CARDS,
             "-frames:v", s["n"], "-vf", f"fps={FPS},format=yuv420p", *ENC, "-threads", "4", out])
        out.replace(done)
        print(f"[{k + 1}/{n_total}] encoded {done.name}", flush=True)
        return k, done
    vf = _video_filter() + _blur_filter(s["src_t"], s["n"] / FPS)
    fades = ""
    if s["fade_in"]:
        dur_in = min(0.4, s["n"] / FPS)
        fades += f",fade=t=in:st=0:d={dur_in:.4f}:color={BLUE}"
    if s["fade_out"]:
        dur_out = min(0.5, s["n"] / FPS)
        st_out = max(0.0, (s["n"] - frames(dur_out)) / FPS)
        fades += f",fade=t=out:st={st_out:.4f}:d={dur_out:.4f}:color={BLUE}"
    if s["overlay"]:
        lo_t = s["part"] * plan.HEAD_SECONDS + s["g0"] / FPS
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{s['src_t']:.4f}", "-i", SRC,
             "-c:v", "libvpx-vp9", "-ss", f"{lo_t:.4f}", "-i", LOWERS,
             "-filter_complex",
             f"[0:v]{vf}[b];[1:v]fps={FPS},format=rgba[o];[b][o]overlay=0:0:format=auto:shortest=1{fades}[v]",
             "-map", "[v]", "-frames:v", s["n"], *ENC, "-threads", "4", out])
    else:
        run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{s['src_t']:.4f}", "-i", SRC,
             "-vf", vf + fades, "-frames:v", s["n"], *ENC, "-threads", "4", out])
    out.replace(done)
    print(f"[{k + 1}/{n_total}] encoded {done.name}", flush=True)
    return k, done


def encode_segments(segs):
    WORK.mkdir(parents=True, exist_ok=True)
    listing = [None] * len(segs)
    n_total = len(segs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(2, min(4, (os.cpu_count() or 4) // 2))) as ex:
        futures = [ex.submit(encode_one, k, s, n_total) for k, s in enumerate(segs)]
        for fut in concurrent.futures.as_completed(futures):
            k, out = fut.result()
            listing[k] = out
    return listing


def build_audio(segs, out_wav):
    """Single filter graph over clean.wav: speech trims, subtle card whooshes, edge fades."""
    inputs = ["-i", CLEAN, "-f", "lavfi", "-i", "anoisesrc=d=0.7:c=pink:a=0.6:r=48000"]
    chain = []
    for k, s in enumerate(segs):
        d = s["n"] / FPS
        if s["kind"] == "card":
            chain.append(
                f"anullsrc=r=48000:cl=mono,atrim=0:{d:.5f}[sil{k}];"
                f"[1:a]asplit=2[w1_{k}][w2_{k}];"
                f"[w1_{k}]lowpass=f=2400,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.35,volume=0.22,adelay=100[wa{k}];"
                f"[w2_{k}]lowpass=f=1800,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.3,volume=0.18,adelay={int((d - 0.55) * 1000)}[wb{k}];"
                f"[sil{k}][wa{k}][wb{k}]amix=inputs=3:duration=first:normalize=0,atrim=0:{d:.5f},asetpts=N/SR/TB[a{k}]"
            )
        else:
            f = ""
            if s["fade_in"]:
                dur_in = min(0.4, d)
                f += f",afade=t=in:st=0:d={dur_in:.5f}"
            if s["fade_out"]:
                dur_out = min(0.5, d)
                st_out = max(0.0, d - dur_out)
                f += f",afade=t=out:st={st_out:.5f}:d={dur_out:.5f}"
            chain.append(f"[0:a]atrim=start={s['src_t']:.5f}:duration={d:.5f},asetpts=N/SR/TB{f}[a{k}]")
    labels = "".join(f"[a{k}]" for k in range(len(segs)))
    graph = ";".join(chain) + f";{labels}concat=n={len(segs)}:v=0:a=1[aout]"
    (WORK / "audio_graph.txt").write_text(graph)
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *inputs,
         "-filter_complex_script", WORK / "audio_graph.txt",
         "-map", "[aout]", "-ac", "1", "-c:a", "pcm_s16le", out_wav])


def chapters(segs):
    t, rows = 0.0, []
    for s in segs:
        if s["kind"] == "card":
            if s["tag"] == "agenda":
                rows.append((t, "Overview"))
            else:
                rows.append((t, plan.PARTS[s["part"]]["en"]))
        t += s["n"] / FPS
    return rows


def main():
    only = None
    if "--only-part" in sys.argv:
        only = int(sys.argv[sys.argv.index("--only-part") + 1]) - 1
    segs = build_segments(only)
    listing = encode_segments(segs)
    tag = f"part{only + 1}" if only is not None else "final"
    out_wav = WORK / f"audio_{tag}.wav"
    build_audio(segs, out_wav)
    vlist = WORK / f"video_{tag}.txt"
    vlist.write_text("".join(f"file '{p}'\n" for p in listing))
    out_name = getattr(plan, "OUTPUT_NAME", "session_final.mp4")
    out = HERE / "out" / (f"review_{tag}.mp4" if only is not None else out_name)
    run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", vlist, "-i", out_wav,
         "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", out])
    if only is None:
        lines = [f"{plan.format_time(t)} {name}" for t, name in chapters(segs)]
        (HERE / "out" / "chapters.txt").write_text("\n".join(lines) + "\n")
    print("DONE", out)


if __name__ == "__main__":
    main()
