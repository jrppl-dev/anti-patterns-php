import datetime

from library import manager
from library.utils import *


def make_report(m, type, csv=False, lines=[]):
    lines = list(lines)
    if type == "loans":
        if csv:
            lines.append("id,member,book,due,late")
        for l in manager.db.execute("select * from loans").fetchall():
            if l[5] == None:
                member = manager.db.execute("select name from members where id = " + str(l[1])).fetchone()
                book = manager.db.execute("select title from books where id = " + str(l[2])).fetchone()
                late = datetime.date.fromisoformat(l[4]) < datetime.date.today()
                if csv:
                    lines.append(str(l[0]) + "," + member[0] + "," + book[0] + "," + l[4] + "," + ("yes" if late else "no"))
                else:
                    lines.append(member[0] + ": " + book[0] + " until " + format_date(l[4]) + (" LATE" if late else ""))
    elif type == "fines":
        if csv:
            lines.append("member,total")
        for member in manager.db.execute("select * from members").fetchall():
            total = 0
            for l in manager.db.execute("select * from loans where member_id = " + str(member[0])).fetchall():
                if l[6] != None and l[7] == 0:
                    total = total + l[6]
                # also count books that are late now
                if l[5] == None and member[3] != "teacher":
                    days = (datetime.date.today() - datetime.date.fromisoformat(l[4])).days
                    if days > 0:
                        total = total + min(days * 0.2, 10)
            if total > 0:
                if csv:
                    lines.append(member[1] + "," + str(round(total, 2)))
                else:
                    lines.append(member[1] + ": " + "%.2f" % total + " " + SETTINGS["currency"])
    elif type == "popular":
        if csv:
            lines.append("book,loans")
        counts = {}
        for l in manager.db.execute("select * from loans").fetchall():
            if l[2] in counts:
                counts[l[2]] = counts[l[2]] + 1
            else:
                counts[l[2]] = 1
        for k in sorted(counts.keys(), key=lambda x: -counts[x]):
            book = manager.db.execute("select title from books where id = " + str(k)).fetchone()
            if csv:
                lines.append(book[0] + "," + str(counts[k]))
            else:
                lines.append(book[0] + ": " + str(counts[k]))
    else:
        return "Unknown report"
    return "\n".join(lines)
