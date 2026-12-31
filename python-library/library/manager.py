import datetime
import os
import sqlite3

from library import utils

db = None


class LibraryManager:
    """This class manages the library."""

    def __init__(self):
        global db
        self.path = os.environ.get("LIBRARY_DB", "library.db")
        db = sqlite3.connect(self.path)
        db.execute("create table if not exists books (id integer primary key, title text, author text, category text, status text)")
        db.execute("create table if not exists members (id integer primary key, name text, email text, type text)")
        db.execute("create table if not exists loans (id integer primary key, member_id int, book_id int, start text, due text, returned text, fine real, paid int)")

    # adds a book
    def addBook(self, title, author, category):
        c = db.execute("insert into books (title, author, category, status) values (?, ?, ?, 'available')", (title, author, category))
        db.commit()
        return c.lastrowid

    # adds a member
    def addMember(self, name, email, type):
        if not utils.is_valid_email(email):
            return -1
        c = db.execute("insert into members (name, email, type) values (?, ?, ?)", (name, email, type))
        db.commit()
        return c.lastrowid

    def process(self, id, book_id, is_borrow, notify=True):
        if is_borrow:
            member = db.execute("select * from members where id = " + str(id)).fetchone()
            book = db.execute("select * from books where id = " + str(book_id)).fetchone()
            if member != None and book != None:
                if book[4] == "available":
                    count = 0
                    unpaid = 0
                    for l in db.execute("select * from loans").fetchall():
                        if l[1] == id:
                            if l[5] == None:
                                count = count + 1
                            if l[6] != None and l[6] > 0 and l[7] == 0:
                                unpaid = unpaid + l[6]
                    if member[3] == "student":
                        max = 3
                    elif member[3] == "teacher":
                        max = 10
                    else:
                        max = 2
                    if count < max:
                        # members with more than 5 euros of fines can not borrow
                        if unpaid <= 5:
                            start = datetime.date.today()
                            due = start + datetime.timedelta(days=utils.get_days(member[3]))
                            c = db.execute("insert into loans (member_id, book_id, start, due, paid) values (?, ?, ?, ?, 0)", (id, book_id, start.isoformat(), due.isoformat()))
                            db.execute("update books set status = 'borrowed' where id = " + str(book_id))
                            db.commit()
                            if notify:
                                utils.send_email(member[2], "You borrowed " + book[1])
                            return (c.lastrowid, due)
                        else:
                            return -4
                    else:
                        return -3
                else:
                    return -2
            else:
                return -1
        else:
            loan = db.execute("select * from loans where id = " + str(id)).fetchone()
            if loan == None or loan[5] != None:
                return -1
            member = db.execute("select * from members where id = " + str(loan[1])).fetchone()
            fine = utils.calculate_fine(loan[4], member[3])
            db.execute("update loans set returned = ?, fine = ? where id = ?", (datetime.date.today().isoformat(), fine, id))
            db.execute("update books set status = 'available' where id = " + str(loan[2]))
            db.commit()
            if notify:
                utils.send_email(member[2], "Thanks for returning the book")
            return fine

    def search(self, text):
        return db.execute("select * from books where title like '%" + text + "%' or author like '%" + text + "%'").fetchall()

    def getOverdue(self):
        res = []
        for l in db.execute("select * from loans").fetchall():
            if l[5] == None:
                if datetime.date.fromisoformat(l[4]) < datetime.date.today():
                    res.append(l)
        return res
