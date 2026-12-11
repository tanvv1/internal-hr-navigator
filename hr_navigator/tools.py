import json
import logging
from .data import EMPLOYEES, USER_PROFILES

log = logging.getLogger("hr.tools")

LEAVE_TYPES = ("casual", "sick", "earned", "comp_off")

current_user = {"employee_id": None, "is_hr": False}


def set_current_user(employee_id):
    profile = USER_PROFILES[employee_id]
    current_user["employee_id"] = employee_id
    current_user["is_hr"] = profile["is_hr"]


def get_leave_balance(employee_id, leave_type):
    emp_id = employee_id.strip().upper()

    # Normal employees can only view their own leave balance
    if emp_id != current_user["employee_id"] and not current_user["is_hr"]:
        return json.dumps({
            "error": "not_authorised",
            "message": "You can only view your own leave balance."
        })

    emp = EMPLOYEES.get(emp_id)

    if emp is None:
        return json.dumps({
            "error": "not_found",
            "message": f"No employee with ID {emp_id}."
        })

    kind = leave_type.strip().lower()

    if kind not in LEAVE_TYPES:
        return json.dumps({
            "error": "bad_leave_type",
            "message": f"Leave type must be one of {list(LEAVE_TYPES)}."
        })

    return json.dumps({
        "employee_id": emp_id,
        "name": emp["name"],
        "leave_type": kind,
        "days_remaining": emp[kind]
    })


def get_employee_directory(department):
    dept = department.strip().lower()

    people = [
        {
            "employee_id": eid,
            "name": e["name"],
            "location": e["location"]
        }
        for eid, e in EMPLOYEES.items()
        if e["department"].lower() == dept
    ]

    return json.dumps({
        "department": department,
        "count": len(people),
        "employees": people
    })


TOOL_REGISTRY = {
    "get_leave_balance": get_leave_balance,
    "get_employee_directory": get_employee_directory,
}


if __name__ == "__main__":
    set_current_user("E101")

    print(get_leave_balance("E101", "casual"))
    print(get_leave_balance("E102", "sick"))
    print(get_leave_balance("e101", "bonus"))
    print(get_employee_directory("Engineering"))

    set_current_user("E102")
    print(get_leave_balance("E999", "sick"))
