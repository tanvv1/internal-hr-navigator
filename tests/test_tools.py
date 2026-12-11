
"""Offline tests: no Azure connection needed. Run with: python -m pytest -q"""

import json

from hr_navigator.engine import run_tool
from hr_navigator.tools import (
    get_employee_directory,
    get_leave_balance,
    set_current_user,
)


def test_employee_sees_own_balance() -> None:
    set_current_user("E101")
    assert json.loads(get_leave_balance("E101", "casual"))["days_remaining"] == 5


def test_employee_id_is_case_insensitive() -> None:
    set_current_user("E101")
    assert json.loads(get_leave_balance("e101", "sick"))["days_remaining"] == 8


def test_employee_cannot_see_others() -> None:
    set_current_user("E101")
    assert json.loads(get_leave_balance("E102", "sick"))["error"] == "not_authorised"


def test_hr_can_see_others() -> None:
    set_current_user("E102")
    assert json.loads(get_leave_balance("E103", "sick"))["days_remaining"] == 6


def test_unknown_employee_for_hr() -> None:
    set_current_user("E102")
    assert json.loads(get_leave_balance("E999", "sick"))["error"] == "not_found"


def test_bad_leave_type() -> None:
    set_current_user("E101")
    assert json.loads(get_leave_balance("E101", "bonus"))["error"] == "bad_leave_type"


def test_directory_lists_engineering() -> None:
    names = [
        e["name"]
        for e in json.loads(get_employee_directory("Engineering"))["employees"]
    ]
    assert names == ["Aarav Sharma", "Neha Singh"]


def test_unknown_tool_is_handled() -> None:
    assert json.loads(run_tool("fire_employee", "{}"))["error"] == "unknown_tool"


def test_malformed_json_is_handled() -> None:
    result = json.loads(run_tool("get_leave_balance", "{employee_id: E101"))
    assert result["error"] == "bad_arguments"


def test_missing_argument_is_handled() -> None:
    set_current_user("E101")
    result = json.loads(run_tool("get_leave_balance", '{"employee_id": "E101"}'))
    assert result["error"] == "bad_arguments"
