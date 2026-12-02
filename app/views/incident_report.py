# -*- coding: utf-8 -*-
"""Page 5: analyst notes and the generated incident report."""

from __future__ import annotations

import io
import zipfile

import streamlit as st

from config import (
    ANALYST_NAME,
    BRAND_NAME,
    DATA_DIR,
    REPORTS_DIR,
    SCREENSHOTS_DIR,
    SHIFT_LABEL,
    WALKTHROUGH_TRANSCRIPT,
)
from data_loader import DataBundle
from report_builder import build_context, build_markdown, key_findings
from theme import footer, glossary, hero, note, section


@st.cache_data(show_spinner=False)
def _evidence_zip(report_markdown: str, alerts_csv: str) -> bytes:
    """Bundle the report, raw data, and page screenshots into one download."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("Incident_Report.md", report_markdown)
        archive.writestr("factory_alerts.csv", alerts_csv)
        archive.writestr(
            "README_evidence.txt",
            "Odin Fit Cyber Defence Command Centre - evidence bundle\n"
            "All data is fictional practice data.\n\n"
            "data/         raw CSV logs used by the dashboard\n"
            "screenshots/  one screenshot of every page\n"
            "reports/      blank report template\n"
            "videos/       walkthrough recording script\n",
        )
        for name in (
            "login_logs.csv",
            "network_logs.csv",
            "messages.csv",
            "factory_security_logs.csv",
        ):
            path = DATA_DIR / name
            if path.is_file():
                archive.write(path, f"data/{name}")
        for shot in sorted(SCREENSHOTS_DIR.glob("*.png")):
            archive.write(shot, f"screenshots/{shot.name}")
        template = REPORTS_DIR / "Incident_Report_Template.md"
        if template.is_file():
            archive.write(template, "reports/Incident_Report_Template.md")
        if WALKTHROUGH_TRANSCRIPT.is_file():
            archive.write(WALKTHROUGH_TRANSCRIPT, "videos/Walkthrough_Transcript.md")
    return buffer.getvalue()


def render(bundle: DataBundle) -> None:
    context = build_context(bundle)
    risk = context["risk"]

    hero(
        "Incident report",
        "Turn the alerts into a short, evidence-based report: what happened, how serious it is, "
        f"and what {BRAND_NAME} should do next. The draft below is generated from the same rules "
        "as the dashboard.",
        [
            f"Analyst <strong>{ANALYST_NAME}</strong>",
            f"Risk <strong>{risk['score']}/100</strong> &middot; {risk['band']}",
            "Markdown report",
            "Toy logs only",
        ],
    )

    metrics = st.columns(4, gap="medium")
    metrics[0].metric("Alerts in report", risk["total"])
    metrics[1].metric("Critical", risk["counts"]["Critical"])
    metrics[2].metric("High", risk["counts"]["High"])
    metrics[3].metric("Messages analysed", len(bundle.messages))

    notes_column, download_column = st.columns([1.1, 1], gap="large")

    with notes_column:
        section("Analyst notes", "Saved with your report draft")
        notes = st.text_area(
            "Notes for the report",
            key="investigation_notes",
            height=170,
            placeholder=(
                "Example: the admin account is the priority. It failed four times from an "
                "outside address (203.0.113.45), succeeded at 09:15, then downloaded "
                "staff_list.csv at 09:17."
            ),
        )

    with download_column:
        section("Download evidence", "Everything a facilitator needs to check")
        report_markdown = build_markdown(context, notes=notes)
        alerts_csv = context["factory_alerts"].to_csv(index=False)
        st.download_button(
            "Download everything (ZIP)",
            _evidence_zip(report_markdown, alerts_csv),
            file_name="OdinFit_Evidence_Bundle.zip",
            mime="application/zip",
            key="report_download_zip",
            width="stretch",
        )
        st.caption("The ZIP holds the report, all four raw CSVs, and a screenshot of every page.")
        st.download_button(
            "Download Incident_Report.md",
            report_markdown.encode("utf-8"),
            file_name="Incident_Report.md",
            mime="text/markdown",
            key="report_download_md",
            width="stretch",
        )
        st.download_button(
            "Download the factory alerts (CSV)",
            alerts_csv.encode(),
            file_name="factory_alerts.csv",
            mime="text/csv",
            key="report_download_alerts",
            width="stretch",
        )
        st.download_button(
            "Download the message evidence (CSV)",
            context["bundle"].messages.to_csv(index=False).encode(),
            file_name="messages_evidence.csv",
            mime="text/csv",
            key="report_download_messages",
            width="stretch",
        )
        st.caption(
            f"The saved copy lives at reports/Incident_Report.md. Use "
            "`python app/report_builder.py` to refresh it after changing data or thresholds."
        )
        if notes:
            st.success("Your notes will be added as section 9 of the report.", icon="\u270e")

    section("Auto-generated findings", "Use these as the backbone of your report")
    for finding in key_findings(context):
        st.markdown(f"- {finding}")

    section("Report preview", "This is the exact text in the download button")
    with st.expander("Show the full generated report", expanded=False):
        st.markdown(report_markdown)

    existing = REPORTS_DIR / "Incident_Report.md"
    if existing.exists():
        st.caption(
            f"Last saved report: {existing.name} "
            f"({existing.stat().st_size:,} bytes). Shift: {SHIFT_LABEL}."
        )

    note(
        "<strong>Before you submit:</strong> read the generated report and rewrite the summary "
        "and reflection in your own voice. A strong report explains the evidence and admits "
        "what it cannot prove. Quote the evidence rows by their time/username/device so "
        "anyone can verify the finding."
    )

    glossary(
        [
            ("Incident report", "A Markdown document that summarises your findings, risk "
             "assessment, and recommended actions. It is built from the same rules as the "
             "dashboard, so the numbers cannot drift apart."),
            ("Executive summary", "A one-paragraph statement of what happened, what is "
             "risky, and what should be done next. This is the most-read section."),
            ("Findings", "The evidence-based statements that describe each alert, its "
             "severity, the rows that caused it, and the recommended defensive action."),
            ("Risk assessment", "The section that maps the total risk score to a band "
             "(Guarded/Elevated/Moderate/High) and explains what that means for the shift."),
            ("Recommended actions", "Ordered defensive steps: contain the admin session, "
             "then tighten lockout, add MFA, and control USB usage. Always begin with the "
             "highest-risk finding."),
            ("Safety statement", "The closing remark that reminds everyone this is fictional "
             "practice data and real systems must never be tested without proper authorisation."),
        ]
    )

    footer()
