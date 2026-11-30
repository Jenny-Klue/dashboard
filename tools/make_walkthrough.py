# -*- coding: utf-8 -*-
"""Build the silent walkthrough video shown on the app's Walkthrough page.

Run from the FIT Program folder:

    py tools/make_walkthrough.py

Slide timing comes from a temporary Windows speech rendering, but that speech is
not included in the MP4: you add your own voice-over. The script also writes a
full recording script to videos/Walkthrough_Transcript.md. Slides are drawn with
Pillow and encoded with imageio-ffmpeg's private ffmpeg binary.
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
SCREEN_DIR = OUT_DIR / "screens"

# Real dashboard crops captured by tools/capture_walkthrough_shots.py.
SLIDE_SHOTS: dict[str, list[str]] = {
    "Welcome to your command centre": ["hero.png"],
    "Safety comes first": ["safety.png"],
    "Four practice data files": ["dataquality.png"],
    "Four pages, one story": ["nav.png"],
    "Command Centre": [
        "charts.png", "alerts.png", "logintable.png", "networktable.png", "notes.png",
    ],
    "Six detection rules": ["rules.png"],
    "Severity and the risk score": ["risk.png"],
    "Investigation: find the chain": [
        "timeline.png", "filters.png", "investalert.png", "actions.png",
        "eventlog.png", "eventmix.png",
    ],
    "Message Checker": ["message.png", "signals.png", "scored.png"],
    "Incident Report": ["report.png", "findings.png", "reporttext.png"],
}

# What each screenshot is and what it does, shown under the thumbnail in the video
# and repeated in the recording script.
SHOT_NOTES: dict[str, tuple[str, str]] = {
    "hero.png": (
        "Command Centre overview",
        "The four KPI cards count events, failed logins, alerts, and suspicious messages.",
    ),
    "safety.png": (
        "Safety card",
        "The green sidebar card states that only fictional practice data is used.",
    ),
    "dataquality.png": (
        "Data quality table",
        "Row counts, duplicates, and empty cells show whether the CSV files can be trusted.",
    ),
    "nav.png": (
        "Sidebar navigation",
        "These radio buttons switch between the five pages of the practice dashboard.",
    ),
    "charts.png": (
        "Shift charts",
        "The bars and doughnut show failed logins by user and the login success split.",
    ),
    "alerts.png": (
        "Priority alert table",
        "R1 and R2 alerts appear with colour-coded severity and a recommended action.",
    ),
    "logintable.png": (
        "Login activity table",
        "Filterable rows show each attempt's user, device, result, and location.",
    ),
    "networktable.png": (
        "Network activity table",
        "Transfers are flagged when the destination is suspicious or the payload is large.",
    ),
    "notes.png": (
        "Investigation notes",
        "What you type here is saved and copied into the generated incident report.",
    ),
    "rules.png": (
        "Detection rule book",
        "This expander lists all six rules, their conditions, severities, and actions.",
    ),
    "risk.png": (
        "Investigation risk gauge",
        "The 83 out of 100 score shows how the alert weights add up to a High band.",
    ),
    "filters.png": (
        "Evidence filters",
        "Severity, device, user, and Only alerts narrow the table without changing the score.",
    ),
    "timeline.png": (
        "Event timeline",
        "Each dot is a factory event; the red chain marks the admin login and download.",
    ),
    "investalert.png": (
        "Rule-based alerts",
        "Alerts R3 to R6 show the exact evidence and the action linked to each rule.",
    ),
    "actions.png": (
        "Recommended actions",
        "Ordered defensive steps tell you what to contain first and what to fix next.",
    ),
    "eventlog.png": (
        "Full event log",
        "The raw 149 events behind the timeline, downloadable as a CSV for checking.",
    ),
    "eventmix.png": (
        "Event mix",
        "This chart groups events by type so you can see what filled the shift.",
    ),
    "message.png": (
        "Message prediction",
        "A typed message gets a label, a confidence score, and a highlighted result card.",
    ),
    "signals.png": (
        "Signal words",
        "The bar chart shows which words pushed the classifier towards its decision.",
    ),
    "scored.png": (
        "Scored messages",
        "Every practice message gets a predicted label beside its real label for comparison.",
    ),
    "report.png": (
        "Report builder",
        "Analyst notes and generated findings sit side by side before you download the report.",
    ),
    "findings.png": (
        "Auto-generated findings",
        "The report pulls the top alerts straight from the rules, so findings cannot drift.",
    ),
    "reporttext.png": (
        "Finished report",
        "The Markdown preview shows summary, findings, risk, actions, and the safety statement.",
    ),
}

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
            "Your analyst notes and a report built from the same rules.",
            "It covers summary, evidence, findings, risk, and actions.",
            "Download the Markdown file for your portfolio.",
            "The finished report is saved in the reports folder.",
        ],
        "accent": LOW,
        "voice": (
            "The Incident Report page combines your analyst notes with a report generated "
            "from the same rules as the dashboard. It includes an "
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
            "py tests/run_checks.py runs all 31 automated checks.",
            "Fictional data, careful evidence, clear explanation: that is the skill.",
        ],
        "code": "py tests/run_checks.py",
        "accent": MEDIUM,
        "voice": (
            "To make it yours, open app config dot p y and change the team name, analyst, "
            "and thresholds. Add more rows to any CSV and press Reload practice data. Run "
            "py tests run checks dot p y to check everything still works; all thirty-one "
            "checks pass. Remember: fictional data, careful evidence, and a clear "
            "explanation are the real skills here. Thanks for watching."
        ),
    },
]

# Longer, rewriteable narration script. The MP4 is silent: read these sections
# in your own voice while the matching slide is on screen.
FULL_SCRIPT: dict[str, str] = {
    "Welcome to your command centre": """
Welcome to the Odin Fit Cyber Defence Command Centre. This project is a practice
dashboard for learning how a defensive analyst reads log files and turns alerts
into an incident report. It is built for the FIT Phase 2 Cyber Security project,
but the brand, analyst name, thresholds, and data have been personalised.

Everything you see is fictional. The people, devices, addresses, and events exist
only in four small CSV files. That means you can click every button, change every
filter, and make mistakes safely.

This guide has twelve short sections. First comes safety and the run command.
Then we look at the data, the four dashboard pages, the six detection rules, the
risk score, the main incident, the message classifier, the report, and finally
how to personalise and test your own copy. By the end you should be able to
explain what is happening behind every chart and number on the screen.
""",
    "Safety comes first": """
Before we look at any evidence, we need the most important rule: this is a safe
lab. Nothing in this project touches a real system. Do not scan a real network,
do not try logins on a real account, do not test a real website, and do not
investigate a real person. The only evidence here comes from the toy CSV files in
the data folder.

You will see that rule in the sidebar on every page. It is a green safety card
with a lock icon. The same warning appears at the end of the generated incident
report and in the footer of each page. That repetition is deliberate: a good
defensive analyst always states the scope of their evidence.

This is also why the project can be shared for a school showcase. It demonstrates
defensive thinking, careful evidence handling, and clear communication without
any risk to anyone outside the practice story.
""",
    "Run it from one folder": """
The whole project lives in the FIT Program folder, so the terminal command is
short. Inside you will find five main folders. The app folder holds the page
router, the four page modules, the detection rules, the classifier, the chart
helpers, and the config file. The data folder holds four CSV files. Reports holds
the finished Markdown incident report and a blank template. Screenshots holds
the evidence images. Tests holds the automated check script. There are also two
tool folders: tools builds this video, and videos stores the MP4 and transcript.

Open a terminal in FIT Program. Install the Python packages once with: py minus
m pip install minus r requirements dot txt. From then on, start the app with: py
minus m streamlit run app slash dashboard dot p y. The py launcher chooses the
right Python on Windows, and minus m runs the installed Streamlit module.

Streamlit prints a local address, usually localhost colon eight five zero one.
Open that address in your browser. To stop the server, return to the terminal
and press Control C. The data paths are calculated from the app file itself, so
the app still finds its CSVs even if you launch it from another folder.
""",
    "Four practice data files": """
The data folder contains four tables, and each one answers a different question.

Login logs has five columns: time, user, device, result, and location. It records
who tried to sign in and whether the attempt succeeded or failed. There are
forty-six practice rows.

Network logs has time, device, destination, bytes sent, and category. It records
transfers between devices. Anything over fifty thousand bytes is treated as a
large transfer, and a destination marked suspicious is flagged too. There are
twenty-nine rows.

Messages has an id, the message text, a label such as safe or suspicious, and a
reason. These forty-four short texts train the practice classifier.

Factory security logs is the combined incident story. Its columns are timestamp,
username, ip address, device, event type, severity, and details. There are one
hundred forty-nine rows in chronological order.

When the app starts, data_loader strips stray spaces, lowercases key text,
parses timestamps, drops any row with an unreadable timestamp, and sorts the
factory log. The Command Centre then shows a data-quality table with row counts,
duplicates, and missing cells so you can say whether the evidence is trustworthy.
""",
    "Four pages, one story": """
The sidebar radio control switches between five sections, because the Walkthrough
page comes second. The four working pages tell one continuous story.

Command Centre is the overview. It answers: what was reviewed, what looks wrong,
and can we trust the data?

Investigation is the deep dive. It answers: what happened, in what order, and how
serious is it?

Message Checker is a separate practice model. It answers: can a short text be
sorted into safe, suspicious, or unknown?

Incident Report is the final product. It answers: what do I write down, and what
should the defender do next?

Each page ends with a footer, and most have a download button so you can keep the
evidence. The sidebar also has a Reload practice data button. Use it after you
edit a CSV: it clears the cached tables and rebuilds every chart from the new
rows.
""",
    "Command Centre": """
The Command Centre opens with four KPI cards: events analysed, failed logins,
alerts raised, and suspicious messages. Events analysed is the total of the
login, network, and message rows. Failed logins counts rows where the result is
failed. Alerts raised comes from rules R one and R two on the starter logs.
Suspicious messages counts messages already labelled suspicious in the data.

Below the KPIs are two charts. The first is a horizontal bar chart of failed
logins by user; bars turn orange when a user reaches the failure threshold of
three. The second is a doughnut showing the success versus failure split. A
stacked bar chart then compares normal and suspicious bytes sent by each device.

The priority alert table colours the severity cell red, orange, or yellow so the
most important row stands out. Under it are filters for severity, device, and
user. Try narrowing to one device and watch the tables change.

The analyst notebook is an editable text area. Type what you notice; the text is
saved into the report draft. Finally, the data-quality table reports row counts,
duplicates, and empty cells for each CSV. If that table says Review, investigate
the data before trusting a conclusion.
""",
    "Six detection rules": """
Alerts are not guesses. They come from six rules written in detections dot p y,
and each rule records its evidence and a recommended action.

Rule one, repeated failed logins, fires when one user has three or more failures.
It is High at four or more, because three could be a typo.

Rule two, risky network traffic, fires for a suspicious destination or more than
fifty kilobytes sent. Repeat offenders are treated as High.

Rule three, login burst, looks at a ten-minute window. Three failures from the
same user and I P address inside that window become an alert, and four or more
become High.

Rule four fires when a combined-log row is marked C R I T I C A L. Rule five
catches risky removable media, such as a U S B device on a server or a file
opened from a drive. Rule six spots an unusual password reset marked H I G H.

On the Investigation page you can expand the rule book table to see the ID, the
condition, the severity, and the action for rules three to six. Remember that a
rule is a prompt to look at evidence, not proof of an attack. The thabo burst
stays Medium because the rule needs ten minutes of context.
""",
    "Severity and the risk score": """
Severity is colour-coded so a busy analyst can scan quickly. Critical is red,
High is orange, Medium is yellow, and Low is green. The same colours are used in
tables, charts, the timeline, and the risk gauge.

The risk score is a simple teaching calculation. Critical alerts add twenty
points each, High adds eight, Medium adds three, and Low adds one. The total is
capped at one hundred so a large log cannot produce an impossible number. Only
alerts count, not raw log volume, which means adding benign rows will not inflate
the score.

The score is then placed in a band. Eighty or more is High, fifty or more is
Elevated, twenty or more is Moderate, and below twenty is Guarded. This practice
data reaches eighty-three out of one hundred, so the band is High.

The report explains that this is a teaching score, not a scientific risk
measurement. That honesty matters. In a real job you would need a documented
method, validated thresholds, and a human decision. Here the purpose is to
practise linking a number back to the alerts that created it.
""",
    "Investigation: find the chain": """
The Investigation page brings the one hundred forty-nine factory events together
on a timeline. Each dot is one event, placed by time on the horizontal axis and
by device on the vertical axis. Colour shows severity, and a dashed red line
marks the first Critical event.

The most important finding is the admin chain. Four failed logins arrive from
the outside address 203 dot 0 dot 113 dot 45 between zero nine ten and zero nine
fourteen. A successful login follows at zero nine fifteen, then staff list dot
c s v is downloaded at zero nine seventeen. Because the failures and the success
belong to the same session, treat the chain as one incident, not four separate
nuisances. Containment comes first.

Other findings support that story. Guest and helper accounts produce repeated
failure bursts, and laptop dash zero four sends about seven hundred eighteen
kilobytes to an unknown site. They deserve follow-up but they are not the main
incident.

Use the filters to narrow severity, device, and user, or switch on Only alerts.
The risk gauge stays based on every alert, so filtering the table never changes
the score. The recommended actions are ordered: contain the admin session, then
tighten lockout, multi-factor authentication, and U S B controls. You can
download both the alert table and the filtered event log as C S V files.
""",
    "Message Checker": """
The Message Checker uses a Naive Bayes classifier trained on the forty-four
practice messages. Naive Bayes learns which words appear more often in each
label. It is small, fast, and easy to explain, which makes it a good teaching
model.

Type a short message and the app predicts safe, suspicious, or I do not know.
The prediction card shows a confidence percentage. A coloured horizontal bar
chart lists the words that pushed the model towards suspicious, with their
relative weights. Below that, a scored table shows what the model thinks about
every practice message.

In the tests, the phishing example is classified as suspicious with one hundred
percent confidence, and the meeting example as safe with about ninety-nine
percent. Cross-validated accuracy is around eighty-six percent. The model can
also admit that it does not know when a message is too different from anything
it learned.

That limitation is important. This is a toy model, not a real spam filter. It
does not understand meaning, it does not check links safely, and it must never be
used on real messages. Here it demonstrates how a classifier can support a
decision while a human still checks the evidence.
""",
    "Incident Report": """
The Incident Report page is where the investigation becomes a deliverable. The
left side has an Analyst notes box. Whatever you typed in the Command Centre
notebook appears here, and you can edit it before generating the report. The
right side shows the generated Markdown and a download button.

The report is built by report_builder dot p y from the same data and rules as the
dashboard, so the numbers cannot drift apart. It contains eight sections:
executive summary, evidence reviewed, findings, risk assessment, recommended
actions, reflection, appendices, and a closing safety statement. The executive
summary names the admin chain and the eighty-three out of one hundred risk. The
findings section lists the alerts with their evidence. The actions section
explains what to do first and why.

A finished copy is saved in reports slash Incident_Report dot md, and a blank
reports slash Incident_Report_Template dot md is provided for your own write-up.
Screenshots of all five pages live in the screenshots folder. Together, the
report, transcript, screenshots, and CSV downloads are the evidence for the
project badges.
""",
    "Make it yours": """
Personalisation starts in app slash config dot p y. Change BRAND_NAME and the
team, analyst, facility, shift, and colours at the top. Change the failure
thresholds, the fifty-kilobyte transfer limit, or the ten-minute burst window to
test different rules. Change SEVERITY_WEIGHTS or RISK_BANDS if you want a stricter
or softer score. The rest of the app reads those settings, so you do not need to
edit the page code.

You can also add more rows to any CSV. Keep the same column names, then press
Reload practice data in the sidebar. If a rule no longer fires, check the
evidence before changing the rule.

Run py tests slash run_checks dot p y from the FIT Program folder. The script
checks file loading, row counts, duplicates, timestamps, every rule, the risk
band, both classifier labels, the unknown-message path, report sections, and the
walkthrough video, its real dashboard screenshots, and the recording script.
Thirty-one checks should pass, and the command exits with
code one if anything fails.

If you change the dashboard layout, run tools slash capture_walkthrough_shots
dot p y while the app is running to refresh the real screenshots. Then edit
tools slash make_walkthrough dot p y and run it again. The slides, this
recording script, and the MP4 will all be regenerated together.

The real skills here are not the colours or the charts. They are staying within
a safe scope, recording evidence, explaining why an alert might be benign, and
writing an action someone can actually take. Fictional data, careful evidence,
clear explanation. Thank you for watching.
""",
}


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


def draw_shot_slide(slide: dict[str, object], index: int, shot: str) -> Image.Image:
    """Draw a slide that pairs the page explanation with one real screenshot."""
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    for x in range(0, WIDTH, 40):
        draw.line((x, 0, x, HEIGHT), fill=GRID, width=1)
    for y in range(0, HEIGHT, 40):
        draw.line((0, y, WIDTH, y), fill=GRID, width=1)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)

    draw.text((72, 34), "ODIN FIT TEAM  /  CYBER DEFENCE COMMAND CENTRE",
              font=font(FONT_BOLD, 16), fill=ACCENT)
    draw.text((1132, 26), f"{index:02d}", font=font(FONT_BOLD, 78), fill=(30, 53, 78))

    title_font = font(FONT_BOLD, 42)
    y = 72
    for line in wrap(str(slide["title"]), 40):
        draw.text((72, y), line, font=title_font, fill=(240, 247, 255))
        y += 50
    top = max(y + 12, 148)

    draw.text((72, top), "WHAT YOU ARE LOOKING AT", font=font(FONT_BOLD, 15), fill=ACCENT)
    bullet_font = font(FONT_REG, 19)
    by = top + 28
    for bullet in slide["bullets"]:  # type: ignore[union-attr]
        colour = slide.get("accent", ACCENT)
        for number, line in enumerate(wrap(str(bullet), 38)):
            if number == 0:
                draw.ellipse((72, by + 8, 82, by + 18), fill=colour)
            draw.text((92, by), line, font=bullet_font, fill=TEXT)
            by += 27
        by += 10

    panel_x, panel_w = 596, 612
    panel_y, panel_h = top - 6, HEIGHT - top - 62
    draw.rounded_rectangle(
        (panel_x - 8, panel_y - 8, panel_x + panel_w + 8, panel_y + panel_h + 8),
        radius=10, fill=(14, 26, 41), outline=(37, 66, 96),
    )

    shot_path = SCREEN_DIR / shot
    if not shot_path.is_file():
        raise FileNotFoundError(
            f"Missing screenshot: {shot_path}. Run py tools/capture_walkthrough_shots.py "
            "while the app is running."
        )
    with Image.open(shot_path) as source:
        source = source.convert("RGB")
        max_height = panel_h - 58
        scale = min(panel_w / source.width, max_height / source.height)
        thumb = source.resize(
            (max(1, int(source.width * scale)), max(1, int(source.height * scale))),
            Image.Resampling.LANCZOS,
        )
    image.paste(
        thumb,
        (panel_x + (panel_w - thumb.width) // 2, panel_y + (max_height - thumb.height) // 2),
    )

    label, note = SHOT_NOTES.get(shot, (shot.replace(".png", ""), ""))
    draw.text((panel_x, panel_y + panel_h - 50), f"SCREENSHOT: {label}",
              font=font(FONT_BOLD, 16), fill=ACCENT)
    caption_y = panel_y + panel_h - 50
    for line in wrap(note, 72)[:2]:
        caption_y += 20
        draw.text((panel_x, caption_y), line, font=font(FONT_REG, 15), fill=MUTED)

    progress = (index + 1) / len(SLIDES)
    draw.rectangle((0, HEIGHT - 8, WIDTH, HEIGHT), fill=(20, 36, 54))
    draw.rectangle((0, HEIGHT - 8, int(WIDTH * progress), HEIGHT), fill=ACCENT)
    draw.text((72, HEIGHT - 42), "Fictional practice data  -  defensive learning only",
              font=font(FONT_REG, 16), fill=MUTED)
    draw.text((WIDTH - 190, HEIGHT - 42), f"Slide {index + 1} of {len(SLIDES)}",
              font=font(FONT_REG, 16), fill=MUTED)
    return image


def draw_slide(
    slide: dict[str, object], index: int, shot: str | None = None
) -> Image.Image:
    if shot:
        return draw_shot_slide(slide, index, shot)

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

    transcript = [
        "# Odin Fit walkthrough - recording script",
        "",
        "The walkthrough MP4 has no audio. Read each section in your own voice while its "
        "slide is on screen.",
        "",
    ]
    for number, slide in enumerate(SLIDES, 1):
        title = str(slide["title"])
        transcript.extend(
            [f"## {number}. {title}", "", FULL_SCRIPT.get(title, str(slide["voice"])).strip(), ""]
        )
    transcript.extend(
        [
            "## Screenshot guide",
            "",
            "Every screenshot in the video is a real crop from the dashboard. This is what "
            "each one is and what it does:",
            "",
        ]
    )
    for title, shots in SLIDE_SHOTS.items():
        transcript.append(f"**{title}**")
        transcript.append("")
        for shot in shots:
            label, note = SHOT_NOTES.get(shot, (shot.replace(".png", ""), ""))
            transcript.append(f"- `{shot}` - **{label}**: {note}")
        transcript.append("")
    transcript.append(
        "All names, addresses, and events in this video are fictional practice data."
    )
    (OUT_DIR / "Walkthrough_Transcript.md").write_text(
        "\n".join(transcript) + "\n", encoding="utf-8"
    )

    tmp = Path(tempfile.mkdtemp(prefix="odin_walkthrough_"))
    try:
        # Speech gives each slide a natural holding time, but it is NOT muxed
        # into the final file. The MP4 is silent so you can add your own voice.
        narration, durations = build_narration(tmp)
        concat_lines: list[str] = []
        frame_holds: list[float] = []
        frame_paths: list[Path] = []

        for index, (slide, duration) in enumerate(zip(SLIDES, durations)):
            shots = SLIDE_SHOTS.get(str(slide["title"]), [])
            # One frame per screenshot so each real dashboard section is shown
            # large enough to read. Slides without a screenshot stay text-only.
            frames = shots or [None]
            share = duration / len(frames)
            for offset, shot in enumerate(frames):
                frame_path = tmp / f"frame_{len(frame_paths):03d}.png"
                draw_slide(slide, index, shot).save(frame_path)
                frame_paths.append(frame_path)
                is_last = index == len(SLIDES) - 1 and offset == len(frames) - 1
                frame_holds.append(share + (1.2 if is_last else 0.4))

        for frame_path, hold in zip(frame_paths, frame_holds):
            concat_lines.append(f"file '{frame_path.as_posix()}'")
            concat_lines.append(f"duration {hold:.3f}")
        concat_lines.append(f"file '{frame_paths[-1].as_posix()}'")

        list_path = tmp / "slides.txt"
        list_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        cmd = [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_path),
            "-vf", "scale=1280:720",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p", "-r", "24", "-an",
            str(OUT_FILE),
        ]
        subprocess.run(cmd, check=True)
        print(f"Video written to {OUT_FILE}")
        print(f"Duration: {sum(frame_holds):.1f} seconds")
        print(f"Frames: {len(frame_paths)} ({sum(len(v) for v in SLIDE_SHOTS.values())} with screenshots)")
        print(f"Size: {OUT_FILE.stat().st_size / 1_000_000:.1f} MB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
