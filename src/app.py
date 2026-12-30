import streamlit as st

# Temporary mock data matching the backend menu contract.
MAIN_QUESTIONS = [
    {"id": "account", "question": "Account Support"},
    {"id": "software", "question": "Software Support"},
    {"id": "network", "question": "Network Support"},
    {"id": "hardware", "question": "Hardware Support"},
    {"id": "contact", "question": "Contact Support"},
]


def main() -> None:
    """Render the MenuBot frontend."""

    st.set_page_config(
        page_title="MenuBot",
        page_icon="🤖",
        layout="centered",
    )

    st.title("🤖 MenuBot")
    st.caption("IT Helpdesk Assistant")

    with st.chat_message("assistant"):
        st.write("Hello! Welcome to IT Support. How can I help you today?")

    selected_question = None

    for question in MAIN_QUESTIONS:
        if st.button(
            question["question"],
            key=question["id"],
            width="stretch",
        ):
            selected_question = question

    if selected_question is not None:
        with st.chat_message("user"):
            st.write(selected_question["question"])

        st.info("Subquestion navigation will be added next.")


if __name__ == "__main__":
    main()
