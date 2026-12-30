import json
from pathlib import Path
from typing import TypedDict


class Option(TypedDict):
    id: str
    question: str


class Subquestion(Option):
    answer: str


class MainQuestion(Option):
    subquestions: list[Subquestion]


def load_questions(path: str | Path) -> list[MainQuestion]:
    try:
        with Path(path).open("r", encoding="utf-8") as file:
            data = json.load(file)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {path}: line {exc.lineno}, column {exc.colno}"
        ) from exc

    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid UTF-8 encoding in {path}") from exc

    _validate_questions(data)
    return data


def get_main_questions(
    questions: list[MainQuestion],
) -> list[Option]:
    return [
        {
            "id": question["id"],
            "question": question["question"],
        }
        for question in questions
    ]


def get_subquestions(
    questions: list[MainQuestion],
    main_id: str,
) -> list[Option]:
    for question in questions:
        if question["id"] == main_id:
            return [
                {
                    "id": sub["id"],
                    "question": sub["question"],
                }
                for sub in question["subquestions"]
            ]

    raise KeyError(main_id)


def get_answer(
    questions: list[MainQuestion],
    main_id: str,
    sub_id: str,
) -> str:
    for question in questions:
        if question["id"] == main_id:
            for sub in question["subquestions"]:
                if sub["id"] == sub_id:
                    return sub["answer"]

            raise KeyError(sub_id)

    raise KeyError(main_id)


def _require_text(item: dict, key: str, location: str) -> str:
    value = item.get(key)

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location}: '{key}' must be a nonempty string")

    return value


def _validate_questions(data: object) -> None:
    if not isinstance(data, list) or len(data) != 5:
        raise ValueError("Expected exactly five main questions")

    main_ids = set()

    for index, main in enumerate(data):
        location = f"Main question {index + 1}"

        if not isinstance(main, dict):
            raise ValueError(f"{location} must be an object")  # noqa: TRY004

        main_id = _require_text(main, "id", location)
        _require_text(main, "question", location)

        if main_id in main_ids:
            raise ValueError(f"Duplicate main ID: {main_id}")

        main_ids.add(main_id)

        subquestions = main.get("subquestions")

        if not isinstance(subquestions, list) or len(subquestions) not in (2, 3):
            raise ValueError(f"{location} must contain two or three subquestions")

        sub_ids = set()

        for sub_index, sub in enumerate(subquestions):
            sub_location = f"{location}, subquestion {sub_index + 1}"

            if not isinstance(sub, dict):
                raise ValueError(f"{sub_location} must be an object")  # noqa: TRY004

            sub_id = _require_text(sub, "id", sub_location)
            _require_text(sub, "question", sub_location)
            _require_text(sub, "answer", sub_location)

            if sub_id in sub_ids:
                raise ValueError(f"Duplicate subquestion ID: {sub_id}")

            sub_ids.add(sub_id)
