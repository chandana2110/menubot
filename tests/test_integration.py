import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import chatbot

ROOT_PATH = Path(__file__).resolve().parents[1]
APP_PATH = ROOT_PATH / "src" / "app.py"
DATA_PATH = ROOT_PATH / "data" / "questions.json"

QUESTIONS = json.loads(DATA_PATH.read_text(encoding="utf-8"))

QUESTION_CASES = [
    (main["id"], sub["id"], sub["answer"])
    for main in QUESTIONS
    for sub in main["subquestions"]
]


@pytest.mark.parametrize(
    ("main_id", "sub_id", "expected_answer"),
    QUESTION_CASES,
)
def test_all_predefined_answers(main_id, sub_id, expected_answer):
    """Verify every predefined question and answer through the UI."""

    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception

    app.button(key=f"main_{main_id}").click().run()

    assert not app.exception

    app.button(key=f"sub_{sub_id}").click().run()

    assert not app.exception
    assert expected_answer in [item.value for item in app.markdown]


@pytest.mark.parametrize(
    "contents",
    [None, "{invalid json", "[]"],
    ids=["missing-file", "invalid-json", "invalid-schema"],
)
def test_invalid_question_data(tmp_path, monkeypatch, contents):
    """Verify graceful error handling when question data is invalid."""

    test_path = tmp_path / "questions.json"

    if contents is not None:
        test_path.write_text(contents, encoding="utf-8")

    original_loader = chatbot.load_questions

    def load_test_questions(_path):
        return original_loader(test_path)

    monkeypatch.setattr(
        chatbot,
        "load_questions",
        load_test_questions,
    )

    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception
    assert len(app.error) == 1
    assert app.error[0].value == "Unable to load the support questions."
