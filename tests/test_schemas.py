"""Tests for schemas.py. Run from the repo root with: python -m pytest

What these tests expect schemas.py to have:

    number_lines(text) -> str
        Adds "1: ", "2: ", ... to each line. Blank lines count too.

    validate_grade(data, answer) -> result
        data = {"score": int 0-5, "reason": str, "evidence_lines": list of int}
        Returns an object with .score, .reason and .evidence_lines.
        Raises ValueError if anything is wrong (a pydantic ValidationError
        is a ValueError, so pydantic works here).
"""
import pytest

from schemas import number_lines, validate_grade

ANSWER = "BFS uses a queue.\n\nIt runs in O(V + E)."  # 3 lines, line 2 is blank


def make_grade(**changes):
    grade = {"score": 2, "reason": "Names the queue and the time.", "evidence_lines": [1, 3]}
    grade.update(changes)
    return grade


def test_valid_grade_passes():
    result = validate_grade(make_grade(), ANSWER)
    assert result.score == 2
    assert result.reason == "Names the queue and the time."
    assert result.evidence_lines == [1, 3]


@pytest.mark.parametrize("score", [0, 5])
def test_lowest_and_highest_scores_pass(score):
    assert validate_grade(make_grade(score=score), ANSWER).score == score


@pytest.mark.parametrize("score", [-1, 6, 4.5, "five", None])
def test_bad_scores_fail(score):
    with pytest.raises(ValueError):
        validate_grade(make_grade(score=score), ANSWER)


@pytest.mark.parametrize("field", ["score", "reason", "evidence_lines"])
def test_missing_field_fails(field):
    grade = make_grade()
    del grade[field]
    with pytest.raises(ValueError):
        validate_grade(grade, ANSWER)


@pytest.mark.parametrize("reason", ["", "   "])
def test_empty_reason_fails(reason):
    with pytest.raises(ValueError):
        validate_grade(make_grade(reason=reason), ANSWER)


@pytest.mark.parametrize("line", [0, -1, 4])
def test_line_not_in_answer_fails(line):
    with pytest.raises(ValueError):
        validate_grade(make_grade(evidence_lines=[line]), ANSWER)


def test_empty_answer_can_get_zero():
    grade = make_grade(score=0, reason="No answer given.", evidence_lines=[])
    assert validate_grade(grade, "").score == 0


def test_empty_answer_has_no_lines_to_point_to():
    with pytest.raises(ValueError):
        validate_grade(make_grade(score=0, evidence_lines=[1]), "")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("", ""),
        ("one line", "1: one line"),
        ("first\nsecond", "1: first\n2: second"),
        ("first\n\nthird", "1: first\n2: \n3: third"),
        ("first\r\nsecond", "1: first\n2: second"),  # Windows line endings
    ],
)
def test_number_lines(text, expected):
    assert number_lines(text) == expected
