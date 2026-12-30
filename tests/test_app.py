from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "src" / "app.py"


@pytest.fixture
def app():
    """Create a fresh application instance for each test."""
    return AppTest.from_file(str(APP_PATH)).run()


def test_initial_menu(app):
    """Verify that all five main categories are displayed."""
    labels = [button.label for button in app.button]

    assert not app.exception
    assert "Account Support" in labels
    assert "Software Support" in labels
    assert "Network Support" in labels
    assert "Hardware Support" in labels
    assert "Contact Support" in labels


def test_main_question_selection(app):
    """Verify that selecting a category displays subquestions."""
    app.button(key="main_account").click().run()

    labels = [button.label for button in app.button]

    assert not app.exception
    assert "Reset password" in labels
    assert "Unlock account" in labels
    assert "Change password" in labels


def test_answer_display(app):
    """Verify that selecting a subquestion displays its answer."""
    app.button(key="main_account").click().run()
    app.button(key="sub_reset_password").click().run()

    messages = [element.value for element in app.markdown]

    expected_answer = (
        "Open your organization's password reset portal "
        "and follow the verification instructions."
    )

    assert not app.exception
    assert expected_answer in messages


def test_back_navigation(app):
    """Verify that back navigation clears dependent selections."""
    app.button(key="main_account").click().run()
    app.button(key="sub_reset_password").click().run()
    app.button(key="back_to_sub").click().run()

    assert app.session_state["sub_id"] is None
    assert app.session_state["main_id"] == "account"

    app.button(key="back_to_main").click().run()

    assert app.session_state["main_id"] is None
    assert not app.exception


def test_reset_conversation(app):
    """Verify that reset returns to the initial menu."""
    app.button(key="main_account").click().run()
    app.button(key="sub_reset_password").click().run()
    app.button(key="reset_conversation").click().run()

    assert app.session_state["main_id"] is None
    assert app.session_state["sub_id"] is None

    assert not app.exception


def test_session_state_persistence(app):
    """Verify that selections survive application reruns."""
    app.button(key="main_account").click().run()
    app.run()

    assert app.session_state["main_id"] == "account"
    assert not app.exception


def test_session_isolation(app):
    """Verify that separate application instances keep separate state."""
    second_app = AppTest.from_file(str(APP_PATH)).run()

    app.button(key="main_account").click().run()
    second_app.button(key="main_network").click().run()

    app.button(key="reset_conversation").click().run()

    assert app.session_state["main_id"] is None
    assert second_app.session_state["main_id"] == "network"
    assert not app.exception
    assert not second_app.exception
