# -*- coding: utf-8 -*-
"""Page 2: the silent, screenshot-led guide to the whole project."""

from __future__ import annotations

import streamlit as st

from config import WALKTHROUGH_TRANSCRIPT, WALKTHROUGH_VIDEO
from data_loader import DataBundle
from theme import footer, hero, note, section


def render(bundle: DataBundle) -> None:
    hero(
        "Video walkthrough",
        "Real dashboard screenshots, one explained slide at a time, ready for your own voice.",
        [
            "23 screenshots",
            "No audio track",
            "Fictional data only",
        ],
    )

    if not WALKTHROUGH_VIDEO.is_file():
        st.error(
            f"Missing {WALKTHROUGH_VIDEO}. Run `py tools/make_walkthrough.py` from the "
            "FIT Program folder to rebuild it."
        )
        footer()
        return

    st.video(str(WALKTHROUGH_VIDEO), format="video/mp4")

    download_column, help_column = st.columns([1, 2], gap="large")
    with download_column:
        st.download_button(
            "Download the walkthrough",
            WALKTHROUGH_VIDEO.read_bytes(),
            file_name="OdinFit_Walkthrough.mp4",
            mime="video/mp4",
            width="stretch",
            key="walkthrough_download",
        )
    with help_column:
        st.caption(
            "The video lives in `videos/walkthrough.mp4` and has no audio track. Each slide "
            "shows a real screenshot of a dashboard section with a short explanation of "
            "what it is and what it does. Pause, rewind, or go full screen while you read "
            "the script below in your own voice."
        )

    section("Read along", "Your recording script - read each section over its slide")
    if WALKTHROUGH_TRANSCRIPT.is_file():
        with st.expander("Full recording script (12 sections + screenshot guide)", expanded=False):
            st.markdown(WALKTHROUGH_TRANSCRIPT.read_text(encoding="utf-8"))
    else:
        st.info("Rebuild the video to also rebuild the recording script.")

    note(
        "<strong>How it was made:</strong> "
        "<code>tools/capture_walkthrough_shots.py</code> crops real sections from the "
        "running app into <code>videos/screens/</code>, then "
        "<code>tools/make_walkthrough.py</code> draws each slide with Pillow and encodes "
        "the MP4 without audio, so the voice is yours."
    )

    st.caption(f"Video: {WALKTHROUGH_VIDEO.relative_to(WALKTHROUGH_VIDEO.parents[1])}")
    footer()
