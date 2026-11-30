# -*- coding: utf-8 -*-
"""Page 2: the narrated guide to the whole project."""

from __future__ import annotations

import streamlit as st

from config import WALKTHROUGH_TRANSCRIPT, WALKTHROUGH_VIDEO
from data_loader import DataBundle
from theme import footer, hero, note, section


def render(bundle: DataBundle) -> None:
    hero(
        "Video walkthrough",
        "A narrated guide to the whole app: how to run it, what each page shows, how the "
        "rules and risk score work, and how the incident report is built.",
        [
            "4 min 37 sec",
            "Narrated slides",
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
            "The video lives in `videos/walkthrough.mp4`. Use the controls to pause, rewind, "
            "or turn on full screen. It plays offline and contains no personal information."
        )

    section("Read along", "The same explanation, in text")
    if WALKTHROUGH_TRANSCRIPT.is_file():
        with st.expander("Full transcript (12 sections)", expanded=False):
            st.markdown(WALKTHROUGH_TRANSCRIPT.read_text(encoding="utf-8"))
    else:
        st.info("Rebuild the video to also rebuild its transcript.")

    note(
        "<strong>How it was made:</strong> the slides are drawn with Pillow, the voice uses "
        "the Windows speech engine, and <code>tools/make_walkthrough.py</code> combines them "
        "into this MP4. Edit that script and run it again to change the explanation."
    )

    st.caption(f"Video: {WALKTHROUGH_VIDEO.relative_to(WALKTHROUGH_VIDEO.parents[1])}")
    footer()
