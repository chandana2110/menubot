import json
from pathlib import Path

import pytest

from src.chatbot import (
    MainQuestion,
    get_answer,
    get_main_questions,
    get_subquestions,
    load_questions,
)


@pytest.fixture
def questions() -> list[MainQuestion]:
    path = Path(__file__).resolve().parents[1] / "data" / "questions.json"
    return load_questions(path)


def test_load_questions(questions: list[MainQuestion]):
    assert len(questions) == 5
    assert sum(len(q["subquestions"]) for q in questions) == 13


def test_get_main_questions(questions: list[MainQuestion]):
    result = get_main_questions(questions)

    assert len(result) == 5
    assert result[0] == {
        "id": "account",
        "question": "Account Support",
    }


def test_get_subquestions(questions: list[MainQuestion]):
    result = get_subquestions(questions, "account")

    assert len(result) == 3
    assert result[0]["id"] == "reset_password"


def test_get_answer(questions: list[MainQuestion]):
    result = get_answer(questions, "account", "reset_password")

    assert result == (
        "Open your organization's password reset portal "
        "and follow the verification instructions."
    )


def test_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_questions(tmp_path / "missing.json")


def test_invalid_json(tmp_path: Path):
    path = tmp_path / "invalid.json"
    path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_questions(path)


def test_invalid_encoding(tmp_path: Path):
    path = tmp_path / "invalid.json"
    path.write_bytes(b"\xff")

    with pytest.raises(ValueError, match="Invalid UTF-8"):
        load_questions(path)


def test_unknown_category(questions: list[MainQuestion]):
    with pytest.raises(KeyError, match="unknown"):
        get_subquestions(questions, "unknown")


@pytest.mark.parametrize(
    ("main_id", "sub_id"),
    [
        ("unknown", "reset_password"),
        ("account", "unknown"),
    ],
)
def test_invalid_answer_selection(
    questions: list[MainQuestion],
    main_id: str,
    sub_id: str,
):
    with pytest.raises(KeyError, match="unknown"):
        get_answer(questions, main_id, sub_id)


@pytest.fixture
def raw_questions(questions):
    return json.loads(json.dumps(questions))


def write_json(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "questions.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.mark.parametrize("data", [{}, []])
def test_invalid_root(tmp_path, data):
    path = write_json(tmp_path, data)

    with pytest.raises(ValueError, match="Expected exactly five"):
        load_questions(path)


def test_invalid_main_type(tmp_path, raw_questions):
    raw_questions[0] = None

    with pytest.raises(ValueError, match="must be an object"):
        load_questions(write_json(tmp_path, raw_questions))


def test_missing_required_field(tmp_path, raw_questions):
    del raw_questions[0]["question"]

    with pytest.raises(ValueError, match="nonempty string"):
        load_questions(write_json(tmp_path, raw_questions))


def test_duplicate_main_id(tmp_path, raw_questions):
    raw_questions[1]["id"] = raw_questions[0]["id"]

    with pytest.raises(ValueError, match="Duplicate main ID"):
        load_questions(write_json(tmp_path, raw_questions))


@pytest.mark.parametrize("subquestions", [[], "invalid"])
def test_invalid_subquestions(tmp_path, raw_questions, subquestions):
    raw_questions[0]["subquestions"] = subquestions

    with pytest.raises(ValueError, match="two or three subquestions"):
        load_questions(write_json(tmp_path, raw_questions))


def test_invalid_subquestion_type(tmp_path, raw_questions):
    raw_questions[0]["subquestions"][0] = None

    with pytest.raises(ValueError, match="must be an object"):
        load_questions(write_json(tmp_path, raw_questions))


@pytest.mark.parametrize("answer", ["", "   ", 123])
def test_invalid_answer(tmp_path, raw_questions, answer):
    raw_questions[0]["subquestions"][0]["answer"] = answer

    with pytest.raises(ValueError, match="nonempty string"):
        load_questions(write_json(tmp_path, raw_questions))


def test_duplicate_subquestion_id(tmp_path, raw_questions):
    subs = raw_questions[0]["subquestions"]
    subs[1]["id"] = subs[0]["id"]

    with pytest.raises(ValueError, match="Duplicate subquestion ID"):
        load_questions(write_json(tmp_path, raw_questions))


def test_lookup_order_and_data_integrity(questions):
    original = json.dumps(questions)

    assert get_main_questions(questions) == [
        {"id": main["id"], "question": main["question"]} for main in questions
    ]

    for main in questions:
        assert get_subquestions(questions, main["id"]) == [
            {"id": sub["id"], "question": sub["question"]}
            for sub in main["subquestions"]
        ]

        for sub in main["subquestions"]:
            assert get_answer(questions, main["id"], sub["id"]) == sub["answer"]

    assert json.dumps(questions) == original


def test_subquestion_ids_can_repeat_across_categories(tmp_path, raw_questions):
    first = raw_questions[0]["subquestions"][0]
    second = raw_questions[1]["subquestions"][0]
    second["id"] = first["id"]

    result = load_questions(write_json(tmp_path, raw_questions))

    assert len(result) == 5
