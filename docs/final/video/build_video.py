"""Build the final video from the slides, the narration script and the demo frames.

Run from the repository root with `py -3 docs/final/video/build_video.py [tts|deck|all]`.
Needs PowerPoint (COM via pywin32) and `edge-tts`; `tts` sends the narration text to the
Microsoft Edge online text-to-speech service (the narration holds no private data).

- tts:  one MP3 per section of `narration.md` plus its sentence timings (build/audio/).
- deck: copies `final-slides.pptx`, inserts the demo frames after the interface slide, adds one
        narration clip per slide, sets each slide to advance when its clip ends, exports the MP4
        (build/final-video.mp4) and writes the subtitles (`final-video.srt`).

The number of slides and the place of the demo frames come from the deck itself (python-pptx): the
frames go after the one slide whose text holds DEMO_ANCHOR, and `narration.md` must have exactly the
sections S1..S<slides> plus the D sections of DEMO. Rebuild from the commit that holds the
`final-slides.pptx` the video is meant to show.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.dirname(HERE)
BUILD = os.path.join(HERE, "build")
AUDIO = os.path.join(BUILD, "audio")
FRAMES = os.path.join(HERE, "demo-frames")
DECK_IN = os.path.join(FINAL, "final-slides.pptx")
DECK_OUT = os.path.join(BUILD, "final-video.pptx")
MP4 = os.path.join(BUILD, "final-video.mp4")
SRT = os.path.join(HERE, "final-video.srt")
VOICE = "zh-TW-HsiaoChenNeural"
RATE = "+0%"
PAD_S = 0.8          # silence after each clip before the slide advances
DEMO_ANCHOR = "介面：寬版的兩區版面"  # the demo frames go after the slide with this title
DEMO = [             # (section, frame file, label); the frames show the MVP+ demo entry (85a5c5a)
    ("D1", "d1-mission-input.png", "示範入口 app/demo.py：輸入（模擬，合成資料）"),
    ("D2", "d2-feasible-result.png", "示範入口：規劃結果（模擬，合成資料）"),
    ("D3", "d3-validation.png", "示範入口：Validation（模擬，合成資料）"),
    ("D4", "d4-infeasible-matrix.png", "示範入口：不可行（模擬，合成資料）"),
    ("D5", "d5-failed-candidate.png", "示範入口：代表性失敗候選（模擬，合成資料）"),
    ("D6", "d6-replanning-log.png", "示範入口：重新規劃紀錄（模擬，合成資料）"),
]


def sections() -> dict[str, str]:
    text = open(os.path.join(HERE, "narration.md"), encoding="utf-8").read()
    out = {}
    for block in re.split(r"(?m)^## ", text)[1:]:
        key, _, body = block.partition("\n")
        out[key.strip()] = " ".join(body.split())
    return out


def deck_plan() -> tuple[int, int]:
    """(number of slides, slide number the demo frames follow), read from final-slides.pptx."""
    from pptx import Presentation
    slides = list(Presentation(DECK_IN).slides)
    hits = [i for i, s in enumerate(slides, start=1)
            if any(sh.has_text_frame and DEMO_ANCHOR in sh.text_frame.text for sh in s.shapes)]
    assert len(hits) == 1, ("demo anchor slide", DEMO_ANCHOR, hits)
    return len(slides), hits[0]


def order() -> list[str]:
    n, after = deck_plan()
    keys = [f"S{i}" for i in range(1, n + 1)]
    out = keys[:after] + [d[0] for d in DEMO] + keys[after:]
    assert sorted(out) == sorted(sections()), ("narration sections do not match the deck",
                                               sorted(set(out) ^ set(sections())))
    return out


async def tts_one(key: str, text: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="SentenceBoundary")
    sents = []
    with open(os.path.join(AUDIO, key + ".mp3"), "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] in ("SentenceBoundary", "WordBoundary"):
                sents.append({"start": ch["offset"] / 1e7, "dur": ch["duration"] / 1e7, "text": ch["text"]})
    with open(os.path.join(AUDIO, key + ".json"), "w", encoding="utf-8") as f:
        json.dump(sents, f, ensure_ascii=False, indent=1)


def do_tts() -> None:
    os.makedirs(AUDIO, exist_ok=True)
    sec = sections()
    for key in order():
        asyncio.run(tts_one(key, sec[key]))
        print("tts", key, len(sec[key]))


def cues(text: str, start: float, dur: float, limit: int = 24) -> list[tuple[float, float, str]]:
    """Split one sentence into subtitle lines of at most `limit` characters, timed by length."""
    parts = [p for p in re.split(r"(?<=[，；：、。？！])", text) if p.strip()]
    lines, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > limit:
            lines.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        lines.append(cur)
    total = sum(len(x) for x in lines) or 1
    out, t = [], start
    for x in lines:
        d = dur * len(x) / total
        out.append((t, t + d, x.rstrip("，；：、。")))
        t += d
    return out


def ts(s: float) -> str:
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def do_deck() -> None:
    import win32com.client
    os.makedirs(BUILD, exist_ok=True)
    shutil.copyfile(DECK_IN, DECK_OUT)
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(DECK_OUT, False, False, False)
    try:
        sw, sh = pres.PageSetup.SlideWidth, pres.PageSetup.SlideHeight
        n_slides, demo_after = deck_plan()
        assert pres.Slides.Count == n_slides, (pres.Slides.Count, n_slides)
        print(f"deck: {n_slides} slides; demo frames after slide {demo_after}")
        for n, (_, frame, label) in enumerate(DEMO):
            s = pres.Slides.Add(demo_after + 1 + n, 12)  # ppLayoutBlank
            s.Shapes.AddPicture(os.path.join(FRAMES, frame), False, True, 0, 0, sw, sh)
            tb = s.Shapes.AddTextbox(1, 18, 12, sw * 0.62, 34)
            tb.Fill.Visible = True
            tb.Fill.ForeColor.RGB = 0x5A3A1F  # BGR: dark blue band
            tb.TextFrame.TextRange.Text = label
            tb.TextFrame.TextRange.Font.Size = 18
            tb.TextFrame.TextRange.Font.Bold = True
            tb.TextFrame.TextRange.Font.Color.RGB = 0xFFFFFF
        keys = order()
        assert pres.Slides.Count == len(keys), (pres.Slides.Count, len(keys))
        t0, srt = 0.0, []
        for i, key in enumerate(keys, start=1):
            s = pres.Slides.Item(i)
            s.SlideShowTransition.EntryEffect = 0
            a = s.Shapes.AddMediaObject2(os.path.join(AUDIO, key + ".mp3"), False, True, sw + 10, 10)
            a.AnimationSettings.PlaySettings.PlayOnEntry = True
            a.AnimationSettings.PlaySettings.HideWhileNotPlaying = True
            length = a.MediaFormat.Length / 1000.0
            adv = round(length + PAD_S, 2)
            s.SlideShowTransition.AdvanceOnClick = False
            s.SlideShowTransition.AdvanceOnTime = True
            s.SlideShowTransition.AdvanceTime = adv
            for sent in json.load(open(os.path.join(AUDIO, key + ".json"), encoding="utf-8")):
                srt += cues(sent["text"], t0 + sent["start"], sent["dur"])
            print(f"slide {i:2d} {key:4s} clip {length:6.2f}s start {t0:7.2f}s")
            t0 += adv
        pres.Save()
        # sentence timings from the service can overlap by a few milliseconds; end each line at the next start
        srt = [(a_, min(b_, srt[k + 1][0]) if k + 1 < len(srt) else b_, x) for k, (a_, b_, x) in enumerate(srt)]
        with open(SRT, "w", encoding="utf-8") as f:
            for n, (a_, b_, x) in enumerate(srt, start=1):
                f.write(f"{n}\n{ts(a_)} --> {ts(b_)}\n{x}\n\n")
        print(f"total {t0:.1f}s = {t0 / 60:.2f} min; {len(srt)} subtitle lines")
        if os.path.exists(MP4):
            os.remove(MP4)
        pres.CreateVideo(MP4, True, 5, 1080, 30, 90)
        while pres.CreateVideoStatus in (1, 2):  # in progress / queued
            time.sleep(5)
        print("video status", pres.CreateVideoStatus, "(3 = done)")
    finally:
        pres.Close()
        app.Quit()


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("tts", "all"):
        do_tts()
    if step in ("deck", "all"):
        do_deck()
