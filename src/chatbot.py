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
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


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
