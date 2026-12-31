import datetime

# current settings
SETTINGS = {"fine": 0.20, "max_fine": 10, "currency": "EUR"}


def format_date(d):
    if type(d) == str:
        d = datetime.date.fromisoformat(d)
    return str(d.day).zfill(2) + "/" + str(d.month).zfill(2) + "/" + str(d.year)


def is_valid_email(email):
    if "@" in email:
        if "." in email:
            return True
        else:
            return False
    else:
        return False


def get_days(type):
    # days for each type
    if type == "student":
        return 21
    elif type == "teacher":
        return 60
    else:
        return 14


def calculate_fine(due, type, today=datetime.date.today()):
    if type == "teacher":
        return 0
    days = (today - datetime.date.fromisoformat(due)).days
    if days <= 0:
        return 0
    f = days * SETTINGS["fine"]
    if f > SETTINGS["max_fine"]:
        f = SETTINGS["max_fine"]
    return f


def send_email(to, text):
    # TODO send a real email
    pass
