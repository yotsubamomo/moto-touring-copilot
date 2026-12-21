"""Build the group 11 version of the final video from the deck and narration clips of the original video.

The original deck (docs/final/video/build/final-video.pptx) and clips are only read. The copy gets the new
group number; only the sections whose text differs in narration-g11.md are synthesised again, and their
slides advance with the new clips. All other clips, pictures and timings are those of the original video.

Run from the repository root (Windows, needs PowerPoint, pywin32 and edge-tts; close PowerPoint first):
    py -3 docs/final/group-11/build_video_g11.py

The changed narration text goes to the Microsoft Edge online text-to-speech service (public text only).
Outputs: final-video-g11.mp4 (not in git), final-video-g11.srt; intermediate files in build/ (not in git).
"""
from __future__ import annotations

import asyncio
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent / "video"
sys.path[:0] = [str(HERE), str(VIDEO)]
import build_group11 as g11  # noqa: E402
import build_video as bv  # noqa: E402

BUILD = HERE / "build"
AUDIO = BUILD / "audio"
DECK = BUILD / "final-video-g11.pptx"
MP4 = HERE / "final-video-g11.mp4"
SRT = HERE / "final-video-g11.srt"


def sections(path: Path) -> dict[str, str]:
    blocks = re.split(r"(?m)^## ", path.read_text(encoding="utf-8"))[1:]
    return {key.strip(): " ".join(body.split()) for key, _, body in (b.partition("\n") for b in blocks)}


def synthesise() -> list[str]:
    """Check that narration-g11.md differs only as decided, then make the clips of the changed sections."""
    old, new = sections(VIDEO / "narration.md"), sections(HERE / "narration-g11.md")
    expected = {k: v.replace(g11.OLD_GROUP, g11.NEW_GROUP).replace("這個專題一人進行，大量", "這個專題大量")
                for k, v in old.items()}
    if new != expected:
        raise SystemExit("narration-g11.md differs from narration.md in more than the two agreed places")
    changed = [k for k in new if new[k] != old[k]]
    AUDIO.mkdir(parents=True, exist_ok=True)
    bv.AUDIO = str(AUDIO)
    for key in changed:
        asyncio.run(bv.tts_one(key, new[key]))
    return changed


def build(changed: list[str]) -> None:
    import win32com.client
    g11.require_no_office()
    print("deck", g11.copy_package(Path(bv.DECK_OUT), DECK, [(g11.OLD_GROUP, g11.NEW_GROUP)]))
    app = win32com.client.DispatchEx("PowerPoint.Application")
    pres = app.Presentations.Open(str(DECK), False, False, False)
    try:
        keys = bv.order()
        assert pres.Slides.Count == len(keys), (pres.Slides.Count, len(keys))
        t0, srt = 0.0, []
        for i, key in enumerate(keys, start=1):
            s = pres.Slides.Item(i)
            if key in changed:  # same settings as build_video.do_deck
                s.Shapes.Item(key).Delete()
                a = s.Shapes.AddMediaObject2(str(AUDIO / f"{key}.mp3"), False, True,
                                             pres.PageSetup.SlideWidth + 10, 10)
                a.AnimationSettings.PlaySettings.PlayOnEntry = True
                a.AnimationSettings.PlaySettings.HideWhileNotPlaying = True
                s.SlideShowTransition.AdvanceTime = round(a.MediaFormat.Length / 1000.0 + bv.PAD_S, 2)
            clip = s.Shapes.Item(key).MediaFormat.Length / 1000.0
            adv = round(s.SlideShowTransition.AdvanceTime, 2)
            assert abs(adv - clip - bv.PAD_S) < 0.02, (key, clip, adv)
            timings = (AUDIO if key in changed else VIDEO / "build" / "audio") / f"{key}.json"
            for sent in json.loads(timings.read_text(encoding="utf-8")):
                srt += bv.cues(sent["text"], t0 + sent["start"], sent["dur"])
            print(f"slide {i:2d} {key:4s} clip {clip:6.2f}s start {t0:7.2f}s{'  new' if key in changed else ''}")
            t0 += adv
        pres.Save()
        with open(SRT, "w", encoding="utf-8") as f:
            for n, (start, end, line) in enumerate(srt, start=1):
                end = min(end, srt[n][0]) if n < len(srt) else end  # no overlap with the next line
                f.write(f"{n}\n{bv.ts(start)} --> {bv.ts(end)}\n{line}\n\n")
        print(f"total {t0:.1f}s = {t0 / 60:.2f} min; {len(srt)} subtitle lines", flush=True)
        tmp = BUILD / MP4.name
        tmp.unlink(missing_ok=True)
        pres.CreateVideo(str(tmp), True, 5, 1080, 30, 90)
        while pres.CreateVideoStatus in (1, 2):  # in progress / queued
            time.sleep(5)
        status = pres.CreateVideoStatus
        print("video status", status, "(3 = done)")
        if status != 3:
            raise SystemExit("PowerPoint did not finish the video")
    finally:
        pres.Close()
        g11.quit_powerpoint(app)
    shutil.move(tmp, MP4)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    build(synthesise())
