# hr_data.py
# Mock HR database used by the custom tools.

EMPLOYEES = {
    "E101": {"name": "Aarav Sharma", "department": "Engineering", "location": "Bengaluru",
             "casual": 5, "sick": 8, "earned": 18, "comp_off": 1},

    "E102": {"name": "Priya Verma", "department": "HR", "location": "Gurugram",
             "casual": 2, "sick": 3, "earned": 12, "comp_off": 0},

    "E103": {"name": "Rohan Gupta", "department": "Sales", "location": "Pune",
             "casual": 0, "sick": 6, "earned": 4, "comp_off": 2},

    "E104": {"name": "Neha Singh", "department": "Engineering", "location": "Noida",
             "casual": 7, "sick": 8, "earned": 9, "comp_off": 0},
}

# Who is logged in to the chat. Used for context and access checks.
USER_PROFILES = {
    "E101": {"name": "Aarav Sharma", "department": "Engineering", "location": "Bengaluru",
             "role": "Software Engineer", "work_model": "Hybrid", "is_hr": False},

    "E102": {"name": "Priya Verma", "department": "HR", "location": "Gurugram",
             "role": "HR Business Partner", "work_model": "Office-based", "is_hr": True},
}
