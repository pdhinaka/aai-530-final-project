"""Streamlit AppTest checks of the demo app with no credentials."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
DEFAULT_BRIEF = "Call cache: V3 on Llama 3.3 70B, dev documents"


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("DATABRICKS_CONFIG_PROFILE", raising=False)
    monkeypatch.delenv("DATABRICKS_HOST", raising=False)


def open_app():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception
    return at


def test_brief_tab_opens_on_the_dev_cache_brief():
    at = open_app()
    brief = next(s for s in at.selectbox
                 if s.label == "Source of the brief")
    assert brief.value == DEFAULT_BRIEF
    assert any(o.startswith("Recorded run") for o in brief.options)


def test_offline_analyze_mkt01_comes_from_the_call_cache():
    at = open_app()
    next(s for s in at.selectbox if s.label == "Dev document"
         ).set_value("MKT01")
    at.run()
    at.button[0].click()
    at.run()
    assert not at.exception
    infos = [i.value for i in at.info]
    assert any(i.startswith("Source: call cache.") for i in infos)
