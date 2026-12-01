import os

# profile.txt sits next to expense_data.txt in the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROFILE_FILE = os.path.join(PROJECT_ROOT, "profile.txt")


def calc_balance(income, total_expense):
    balance = income - total_expense
    return balance


def get_status_message(balance):
    """Return the status text, so both the terminal and the GUI can show it."""
    if balance > 0:
        return "Great! You are saving money!"
    elif balance == 0:
        return "You are breaking even."
    else:
        return "***WARNING*** You are over spending!!"


def financial_status(balance):
    print(get_status_message(balance))


def save_profile(name, income):
    """Remember the user's name and monthly income between runs."""
    with open(PROFILE_FILE, "w") as data:
        data.write(f"{name}\n{income}\n")


def load_profile():
    """Return (name, income) saved by save_profile, or ("", 0.0) if there is none."""
    try:
        with open(PROFILE_FILE, "r") as data:
            lines = data.read().splitlines()
        return lines[0], float(lines[1])
    except (FileNotFoundError, IndexError, ValueError):
        return "", 0.0
