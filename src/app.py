from pathlib import Path

import streamlit as st

from src.chatbot import (
    get_answer,
    get_main_questions,
    get_subquestions,
    load_questions,
)

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "questions.json"


def select_main(main_id: str | None) -> None:
    """Select a main question and clear the subquestion."""
    st.session_state.main_id = main_id
    st.session_state.sub_id = None


def select_sub(sub_id: str | None) -> None:
    """Select or clear a subquestion."""
    st.session_state.sub_id = sub_id


def main() -> None:
    """Render the MenuBot frontend."""

    st.set_page_config(
        page_title="MenuBot",
        page_icon="🤖",
        layout="centered",
    )

    st.title("🤖 MenuBot")
    st.caption("IT Helpdesk Assistant")

    # Load and validate questions through the backend.
    try:
        questions = load_questions(DATA_PATH)
    except (OSError, ValueError):
        st.error("Unable to load the support questions.")
        return

    # Initialize navigation state.
    st.session_state.setdefault("main_id", None)
    st.session_state.setdefault("sub_id", None)

    st.button(
        "🔄 Reset conversation",
        key="reset_conversation",
        on_click=select_main,
        args=(None,),
    )

    with st.chat_message("assistant"):
        st.write("Hello! Welcome to IT Support. How can I help you today?")

    # Retrieve the main menu from the backend.
    main_options = get_main_questions(questions)

    selected_main = next(
        (option for option in main_options if option["id"] == st.session_state.main_id),
        None,
    )

    # Screen 1: Main menu.
    if selected_main is None:
        select_main(None)

        for question in main_options:
            st.button(
                question["question"],
                key=f"main_{question['id']}",
                width="stretch",
                on_click=select_main,
                args=(question["id"],),
            )
        return

    with st.chat_message("user"):
        st.write(selected_main["question"])

    # Retrieve subquestions from the backend.
    try:
        sub_options = get_subquestions(
            questions,
            selected_main["id"],
        )
    except KeyError:
        st.error("The selected category is no longer available.")
        return

    selected_sub = next(
        (option for option in sub_options if option["id"] == st.session_state.sub_id),
        None,
    )

    # Screen 2: Subquestion menu.
    if selected_sub is None:
        select_sub(None)

        with st.chat_message("assistant"):
            st.write("Please select an option.")

        for question in sub_options:
            st.button(
                question["question"],
                key=f"sub_{question['id']}",
                width="stretch",
                on_click=select_sub,
                args=(question["id"],),
            )

        st.button(
            "← Back",
            key="back_to_main",
            on_click=select_main,
            args=(None,),
        )
        return

    # Retrieve the predefined answer from the backend.
    try:
        answer = get_answer(
            questions,
            selected_main["id"],
            selected_sub["id"],
        )
    except KeyError:
        st.error("The selected answer is no longer available.")
        return

    # Screen 3: Display the predefined answer.
    with st.chat_message("user"):
        st.write(selected_sub["question"])

    with st.chat_message("assistant"):
        st.write(answer)

    st.button(
        "← Back",
        key="back_to_sub",
        on_click=select_sub,
        args=(None,),
    )


if __name__ == "__main__":
    main()
