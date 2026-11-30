# Odin Fit walkthrough - transcript

## 1. Welcome to your command centre

Welcome to the Odin Fit Cyber Defence Command Centre. This is a practice dashboard for learning how a blue team spots trouble in log files. Everything you will see is fictional, so you can click, filter, and investigate without any risk. This video explains how to run the app, what each page shows, and how the final report is built.

## 2. Safety comes first

Before anything else: this is a safe lab. The logs are toy data made for this project. Nothing here scans a real network, opens a real account, tests a website, or investigates a person. The safety card in the sidebar repeats that rule on every page, and every report ends with the same statement.

## 3. Run it from one folder

Open a terminal in the FIT Program folder. The app folder holds the pages and rules, data holds four CSV files, reports holds your incident report, screenshots holds the evidence, and tests holds the automated checks. Type py minus m streamlit run app dashboard dot p y, then press Enter. The app opens at localhost colon eight five zero one.

## 4. Four practice data files

The data folder has four practice tables. Login logs record who tried to sign in and where from. Network logs record transfers between devices. Messages are short practice texts for the phishing checker. Factory security logs combine one hundred forty-nine events into a single, time-ordered incident story. The loader cleans all four when the app starts.

## 5. Four pages, one story

The sidebar switches between four pages. Command Centre is the overview. Investigation is where you study the combined timeline and risk score. Message Checker tests short texts with a small classifier. Incident Report turns your findings into a report you can download. Start with the Command Centre, then follow the evidence through the other pages.

## 6. Command Centre

The Command Centre shows four headline numbers: events analysed, failed logins, alerts raised, and suspicious messages. Below them are charts for failed logins and network traffic, then the priority alerts. Use the filters to narrow the rows, and the notebook to record what you notice. The data quality table tells you whether the files can be trusted.

## 7. Six detection rules

Alerts come from six written rules. R one flags repeated failed logins, and R two flags risky network transfers. R three catches a burst of failures in ten minutes. R four marks events labelled critical, R five catches risky U S B activity, and R six spots unusual password resets. Every alert carries its evidence and a recommended action.

## 8. Severity and the risk score

Every alert has a colour: red for critical, orange for high, yellow for medium, and green for low. The risk score adds weights of twenty, eight, three and one, then caps the total at one hundred. This practice data scores eighty-three out of one hundred, which is high. It is a teaching score, not a scientific measurement, and the report says so.

## 9. Investigation: find the chain

On the Investigation page, the factory events appear as coloured dots on a timeline. The red chain is the important one: four failed admin logins, then a successful login, then a file download. Treat that chain as the main incident. The risk gauge, filters, alert evidence, and ordered actions all help you explain what happened and what to do first.

## 10. Message Checker

The Message Checker uses a Naive Bayes model trained on the practice messages. Type a short text and it predicts safe, suspicious, or I do not know, with a confidence score. The bar chart shows which words pushed it towards suspicious. This is a toy model: it teaches how classification works, not how to judge real messages.

## 11. Incident Report

The Incident Report page combines a checklist, your analyst notes, and a report generated from the same rules as the dashboard. It includes an executive summary, evidence, findings, risk, and recommended actions. You can download the Markdown file and keep the screenshots as evidence for the project badges. The finished report is saved in the reports folder.

## 12. Make it yours

To make it yours, open app config dot p y and change the team name, analyst, and thresholds. Add more rows to any CSV and press Reload practice data. Run py tests run checks dot p y to check everything still works; all twenty-six checks pass. Remember: fictional data, careful evidence, and a clear explanation are the real skills here. Thanks for watching.

All names, addresses, and events in this video are fictional practice data.
