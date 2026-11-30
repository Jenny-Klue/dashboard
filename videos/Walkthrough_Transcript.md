# Odin Fit walkthrough - recording script

The walkthrough MP4 has no audio. Read each section in your own voice while its slide is on screen.

## 1. Welcome to your command centre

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

## 2. Safety comes first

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

## 3. Run it from one folder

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

## 4. Four practice data files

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

## 5. Four pages, one story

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

## 6. Command Centre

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

## 7. Six detection rules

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

## 8. Severity and the risk score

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

## 9. Investigation: find the chain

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

## 10. Message Checker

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

## 11. Incident Report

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

## 12. Make it yours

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

## Screenshot guide

Every screenshot in the video is a real crop from the dashboard. This is what each one is and what it does:

**Welcome to your command centre**

- `hero.png` - **Command Centre overview**: The four KPI cards count events, failed logins, alerts, and suspicious messages.

**Safety comes first**

- `safety.png` - **Safety card**: The green sidebar card states that only fictional practice data is used.

**Four practice data files**

- `dataquality.png` - **Data quality table**: Row counts, duplicates, and empty cells show whether the CSV files can be trusted.

**Four pages, one story**

- `nav.png` - **Sidebar navigation**: These radio buttons switch between the five pages of the practice dashboard.

**Command Centre**

- `charts.png` - **Shift charts**: The bars and doughnut show failed logins by user and the login success split.
- `alerts.png` - **Priority alert table**: R1 and R2 alerts appear with colour-coded severity and a recommended action.
- `logintable.png` - **Login activity table**: Filterable rows show each attempt's user, device, result, and location.
- `networktable.png` - **Network activity table**: Transfers are flagged when the destination is suspicious or the payload is large.
- `notes.png` - **Investigation notes**: What you type here is saved and copied into the generated incident report.

**Six detection rules**

- `rules.png` - **Detection rule book**: This expander lists all six rules, their conditions, severities, and actions.

**Severity and the risk score**

- `risk.png` - **Investigation risk gauge**: The 83 out of 100 score shows how the alert weights add up to a High band.

**Investigation: find the chain**

- `timeline.png` - **Event timeline**: Each dot is a factory event; the red chain marks the admin login and download.
- `filters.png` - **Evidence filters**: Severity, device, user, and Only alerts narrow the table without changing the score.
- `investalert.png` - **Rule-based alerts**: Alerts R3 to R6 show the exact evidence and the action linked to each rule.
- `actions.png` - **Recommended actions**: Ordered defensive steps tell you what to contain first and what to fix next.
- `eventlog.png` - **Full event log**: The raw 149 events behind the timeline, downloadable as a CSV for checking.
- `eventmix.png` - **Event mix**: This chart groups events by type so you can see what filled the shift.

**Message Checker**

- `message.png` - **Message prediction**: A typed message gets a label, a confidence score, and a highlighted result card.
- `signals.png` - **Signal words**: The bar chart shows which words pushed the classifier towards its decision.
- `scored.png` - **Scored messages**: Every practice message gets a predicted label beside its real label for comparison.

**Incident Report**

- `report.png` - **Report builder**: Analyst notes and generated findings sit side by side before you download the report.
- `findings.png` - **Auto-generated findings**: The report pulls the top alerts straight from the rules, so findings cannot drift.
- `reporttext.png` - **Finished report**: The Markdown preview shows summary, findings, risk, actions, and the safety statement.

All names, addresses, and events in this video are fictional practice data.
