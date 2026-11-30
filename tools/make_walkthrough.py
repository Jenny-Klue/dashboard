# -*- coding: utf-8 -*-
"""Build the narrated walkthrough video shown on the app's Walkthrough page.

Run from the FIT Program folder:

    py tools/make_walkthrough.py

The narration is generated with the Windows speech engine, the slides are drawn
with Pillow, and imageio-ffmpeg supplies a private ffmpeg binary. Nothing in
this script needs a network connection or a real account.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "videos"
OUT_FILE = OUT_DIR / "walkthrough.mp4"

WIDTH, HEIGHT = 1280, 720
BG = (8, 17, 28)
GRID = (17, 30, 46)
ACCENT = (90, 176, 255)
TEXT = (226, 238, 250)
MUTED = (147, 170, 194)
CRITICAL = (255, 77, 109)
HIGH = (255, 143, 77)
MEDIUM = (255, 209, 102)
LOW = (57, 217, 138)

FONT_REG = Path("C:/Windows/Fonts/segoeui.ttf")
FONT_BOLD = Path("C:/Windows/Fonts/seguisb.ttf")
FONT_MONO = Path("C:/Windows/Fonts/consola.ttf")

SLIDES: list[dict[str, object]] = [
    {
        "title": "Welcome to your command centre",
        "bullets": [
            "A practice dashboard for learning how a blue team spots trouble in log files.",
            "Four safe pages, six detection rules, and one generated incident report.",
            "Every row is fictional, so you can click, filter, and explore freely.",
        ],
        "voice": (
            "Welcome to the Odin Fit Cyber Defence Command Centre. This is a practice "
            "dashboard for learning how a blue team spots trouble in log files. Everything "
            "you will see is fictional, so you can click, filter, and investigate without "
            "any risk. This video explains how to run the app, what each page shows, and "
            "how the final report is built."
        ),
    },
    {
        "title": "Safety comes first",
        "bullets": [
            "Toy data only. No real network, account, website, or person is involved.",
            "The safety card sits in the sidebar on every page.",
            "Every report ends with the same defensive-only statement.",
        ],
        "voice": (
            "Before anything else: this is a safe lab. The logs are toy data made for this "
            "project. Nothing here scans a real network, opens a real account, tests a "
            "website, or investigates a person. The safety card in the sidebar repeats "
            "that rule on every page, and every report ends with the same statement."
        ),
    },
    {
        "title": "Run it from one folder",
        "bullets": [
            "app: the pages, rules, and chart helpers.",
            "data: four CSV files. reports: your report. screenshots: evidence.",
            "tests: automated checks. Open a terminal in the FIT Program folder.",
        ],
        "code": "py -m streamlit run app/dashboard.py",
        "voice": (
            "Open a terminal in the FIT Program folder. The app folder holds the pages and "
            "rules, data holds four CSV files, reports holds your incident report, "
            "screenshots holds the evidence, and tests holds the automated checks. Type "
            "py minus m streamlit run app dashboard dot p y, then press Enter. The app "
            "opens at localhost colon eight five zero one."
        ),
    },
    {
        "title": "Four practice data files",
        "bullets": [
            "login_logs.csv: who tried to sign in, from which device and location.",
            "network_logs.csv: transfers between devices and their destinations.",
            "messages.csv: short texts for the phishing classifier.",
            "factory_security_logs.csv: 149 events forming one time-ordered story.",
        ],
        "voice": (
            "The data folder has four practice tables. Login logs record who tried to sign "
            "in and where from. Network logs record transfers between devices. Messages "
            "are short practice texts for the phishing checker. Factory security logs "
            "combine one hundred forty-nine events into a single, time-ordered incident "
            "story. The loader cleans all four when the app starts."
        ),
    },
    {
        "title": "Four pages, one story",
        "bullets": [
            "Command Centre: the overview and starter-log alerts.",
            "Investigation: the combined timeline, risk score, and evidence.",
            "Message Checker: a small classifier for short texts.",
            "Incident Report: your findings turned into a Markdown report.",
        ],
        "voice": (
            "The sidebar switches between four pages. Command Centre is the overview. "
            "Investigation is where you study the combined timeline and risk score. "
            "Message Checker tests short texts with a small classifier. Incident Report "
            "turns your findings into a report you can download. Start with the Command "
            "Centre, then follow the evidence through the other pages."
        ),
    },
    {
        "title": "Command Centre",
        "bullets": [
            "Headline numbers: events, failed logins, alerts, suspicious messages.",
            "Charts show failed logins by user and suspicious network traffic.",
            "Filters narrow the tables. The notebook records what you notice.",
            "The data-quality table checks rows, duplicates, and empty cells.",
        ],
        "voice": (
            "The Command Centre shows four headline numbers: events analysed, failed "
            "logins, alerts raised, and suspicious messages. Below them are charts for "
            "failed logins and network traffic, then the priority alerts. Use the filters "
            "to narrow the rows, and the notebook to record what you notice. The data "
            "quality table tells you whether the files can be trusted."
        ),
    },
    {
        "title": "Six detection rules",
        "bullets": [
            "R1 repeated failed logins. R2 risky network transfers.",
            "R3 a burst of failures in ten minutes.",
            "R4 critical events. R5 risky USB activity. R6 unusual password resets.",
            "Each alert carries evidence and a recommended defensive action.",
        ],
        "voice": (
            "Alerts come from six written rules. R one flags repeated failed logins, and "
            "R two flags risky network transfers. R three catches a burst of failures in "
            "ten minutes. R four marks events labelled critical, R five catches risky U "
            "S B activity, and R six spots unusual password resets. Every alert carries "
            "its evidence and a recommended action."
        ),
    },
    {
        "title": "Severity and the risk score",
        "bullets": [
            "Critical red. High orange. Medium yellow. Low green.",
            "Weights: Critical 20, High 8, Medium 3, Low 1.",
            "Add the weights and cap the total at 100.",
            "This practice data scores 83 out of 100: High.",
        ],
        "accent": CRITICAL,
        "voice": (
            "Every alert has a colour: red for critical, orange for high, yellow for "
            "medium, and green for low. The risk score adds weights of twenty, eight, "
            "three and one, then caps the total at one hundred. This practice data scores "
            "eighty-three out of one hundred, which is high. It is a teaching score, not a "
            "scientific measurement, and the report says so."
        ),
    },
    {
        "title": "Investigation: find the chain",
        "bullets": [
            "Each dot on the timeline is one factory event, coloured by severity.",
            "The red chain is four failed admin logins, a success, then a download.",
            "Treat that chain as the main incident.",
            "The remaining alerts are supporting findings, with ordered actions.",
        ],
        "accent": CRITICAL,
        "voice": (
            "On the Investigation page, the factory events appear as coloured dots on a "
            "timeline. The red chain is the important one: four failed admin logins, then "
            "a successful login, then a file download. Treat that chain as the main "
            "incident. The risk gauge, filters, alert evidence, and ordered actions all "
            "help you explain what happened and what to do first."
        ),
    },
    {
        "title": "Message Checker",
        "bullets": [
            "A Naive Bayes model trained on the practice messages.",
            "It predicts safe, suspicious, or I do not know.",
            "Confidence and signal words show why it decided that.",
            "The scored table lists every practice message.",
        ],
        "accent": HIGH,
        "voice": (
            "The Message Checker uses a Naive Bayes model trained on the practice messages. "
            "Type a short text and it predicts safe, suspicious, or I do not know, with a "
            "confidence score. The bar chart shows which words pushed it towards "
            "suspicious. This is a toy model: it teaches how classification works, not how "
            "to judge real messages."
        ),
    },
    {
        "title": "Incident Report",
        "bullets": [
            "A checklist, your notes, and a report built from the same rules.",
            "It covers summary, evidence, findings, risk, and actions.",
            "Download the Markdown file for your portfolio.",
            "The finished report is saved in the reports folder.",
        ],
        "accent": LOW,
        "voice": (
            "The Incident Report page combines a checklist, your analyst notes, and a "
            "report generated from the same rules as the dashboard. It includes an "
            "executive summary, evidence, findings, risk, and recommended actions. You can "
            "download the Markdown file and keep the screenshots as evidence for the "
            "project badges. The finished report is saved in the reports folder."
        ),
    },
    {
        "title": "Make it yours",
        "bullets": [
            "app/config.py: team, analyst, thresholds, colours, and weights.",
            "Add more rows to any CSV, then press Reload practice data.",
            "py tests/run_checks.py runs all 26 automated checks.",
            "Fictional data, careful evidence, clear explanation: that is the skill.",
        ],
        "code": "py tests/run_checks.py",
        "accent": MEDIUM,
        "voice": (
            "To make it yours, open app config dot p y and change the team name, analyst, "
            "and thresholds. Add more rows to any CSV and press Reload practice data. Run "
            "py tests run checks dot p y to check everything still works; all twenty-six "
            "checks pass. Remember: fictional data, careful evidence, and a clear "
            "explanation are the real skills here. Thanks for watching."
        ),
    },
]


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def wrap(text: str, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if len(trial) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def draw_slide(slide: dict[str, object], index: int) -> Path:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    for x in range(0, WIDTH, 40):
        draw.line((x, 0, x, HEIGHT), fill=GRID, width=1)
    for y in range(0, HEIGHT, 40):
        draw.line((0, y, WIDTH, y), fill=GRID, width=1)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)

    eyebrow = font(FONT_BOLD, 17)
    title_font = font(FONT_BOLD, 45)
    body_font = font(FONT_REG, 25)
    mono_font = font(FONT_MONO, 23)
    small_font = font(FONT_REG, 16)

    draw.text((72, 48), "ODIN FIT TEAM  /  CYBER DEFENCE COMMAND CENTRE",
              font=eyebrow, fill=ACCENT)
    draw.text((1130, 40), f"{index:02d}", font=font(FONT_BOLD, 92), fill=(30, 53, 78))

    title_lines = wrap(str(slide["title"]), 42)
    y = 100
    for line in title_lines:
        draw.text((72, y), line, font=title_font, fill=(240, 247, 255))
        y += 54

    y += 18
    for bullet in slide["bullets"]:  # type: ignore[union-attr]
        colour = slide.get("accent", ACCENT)
        lines = wrap(str(bullet), 82)
        draw.ellipse((78, y + 9, 90, y + 21), fill=colour)
        for line in lines:
            draw.text((106, y), line, font=body_font, fill=TEXT)
            y += 36
        y += 14

    if "code" in slide:
        code = str(slide["code"])
        box = (72, y + 4, 72 + 30 + 15 * len(code), y + 58)
        draw.rounded_rectangle(box, radius=9, fill=(16, 31, 48), outline=(37, 66, 96))
        draw.text((92, y + 18), code, font=mono_font, fill=(126, 216, 255))

    progress = (index + 1) / len(SLIDES)
    draw.rectangle((0, HEIGHT - 8, WIDTH, HEIGHT), fill=(20, 36, 54))
    draw.rectangle((0, HEIGHT - 8, int(WIDTH * progress), HEIGHT), fill=ACCENT)
    draw.text((72, HEIGHT - 42), "Fictional practice data  -  defensive learning only",
              font=small_font, fill=MUTED)
    draw.text((WIDTH - 190, HEIGHT - 42), f"Slide {index + 1} of {len(SLIDES)}",
              font=small_font, fill=MUTED)

    return image


def wav_info(path: Path) -> tuple[int, int, int, float]:
    with wave.open(str(path), "rb") as wav:
        return wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes() / wav.getframerate()


def build_narration(tmp: Path) -> tuple[Path, list[float]]:
    config = [
        {"file": str(tmp / f"voice_{i:02d}.wav"), "text": slide["voice"]}
        for i, slide in enumerate(SLIDES)
    ]
    (tmp / "speech.json").write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")

    ps_script = r'''
Add-Type -AssemblyName System.Speech
$items = Get-Content -Raw -Encoding UTF8 "__CONFIG__" | ConvertFrom-Json
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice("Microsoft Zira Desktop")
$s.Rate = 1
foreach ($item in $items) {
    $s.SetOutputToWaveFile($item.file)
    $s.Speak($item.text)
}
$s.Dispose()
'''.replace("__CONFIG__", str(tmp / "speech.json"))

    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)

    durations: list[float] = []
    frames: list[bytes] = []
    silence: bytes | None = None
    params: tuple[int, int, int] | None = None

    for item in config:
        path = Path(item["file"])
        channels, sampwidth, rate, duration = wav_info(path)
        if params is None:
            params = (channels, sampwidth, rate)
            silence = b"\x00" * int(rate * 0.35) * channels * sampwidth
        elif (channels, sampwidth, rate) != params:
            raise RuntimeError(f"Inconsistent WAV format in {path}")
        with wave.open(str(path), "rb") as wav:
            frames.append(wav.readframes(wav.getnframes()))
        durations.append(duration)
        if silence is not None:
            frames.append(silence)

    merged = tmp / "narration.wav"
    channels, sampwidth, rate = params  # type: ignore[misc]
    with wave.open(str(merged), "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(sampwidth)
        wav.setframerate(rate)
        wav.writeframes(b"".join(frames))
    return merged, durations


def main() -> None:
    for path in (FONT_REG, FONT_BOLD, FONT_MONO):
        if not path.exists():
            raise FileNotFoundError(f"Missing font: {path}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    transcript = ["# Odin Fit walkthrough - transcript", ""]
    for number, slide in enumerate(SLIDES, 1):
        transcript.extend(
            [f"## {number}. {slide['title']}", "", str(slide["voice"]), ""]
        )
    transcript.append(
        "All names, addresses, and events in this video are fictional practice data."
    )
    (OUT_DIR / "Walkthrough_Transcript.md").write_text(
        "\n".join(transcript) + "\n", encoding="utf-8"
    )

    tmp = Path(tempfile.mkdtemp(prefix="odin_walkthrough_"))
    try:
        narration, durations = build_narration(tmp)
        concat_lines: list[str] = []
        for index, (slide, duration) in enumerate(zip(SLIDES, durations)):
            image_path = tmp / f"slide_{index:02d}.png"
            draw_slide(slide, index).save(image_path)
            hold = duration + 0.4 if index < len(SLIDES) - 1 else duration + 1.2
            concat_lines.append(f"file '{image_path.as_posix()}'")
            concat_lines.append(f"duration {hold:.3f}")
        last = (tmp / f"slide_{len(SLIDES) - 1:02d}.png").as_posix()
        concat_lines.append(f"file '{last}'")

        list_path = tmp / "slides.txt"
        list_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        cmd = [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_path),
            "-i", str(narration),
            "-vf", "scale=1280:720",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p", "-r", "24",
            "-c:a", "aac", "-b:a", "128k", "-af", "apad", "-shortest",
            str(OUT_FILE),
        ]
        subprocess.run(cmd, check=True)
        print(f"Video written to {OUT_FILE}")
        print(f"Duration: {sum(durations) + 0.35 * len(SLIDES):.1f} seconds")
        print(f"Size: {OUT_FILE.stat().st_size / 1_000_000:.1f} MB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
