import sys
from library.manager import LibraryManager
from library.reports import *
from library import utils


def main(args):
    m = LibraryManager()
    if len(args) == 0:
        print("Usage: main.py command")
        return 1
    cmd = args[0]
    try:
        if cmd == "add-book":
            r = m.addBook(args[1], args[2], args[3])
            print("Book added with id " + str(r))
        elif cmd == "add-member":
            r = m.addMember(args[1], args[2], args[3])
            if r == -1:
                print("Invalid email")
                return 1
            print("Member added with id " + str(r))
        elif cmd == "borrow":
            r = m.process(int(args[1]), int(args[2]), True)
            if r == -1:
                print("Not found")
                return 1
            elif r == -2:
                print("Book not available")
                return 1
            elif r == -3:
                print("Too many books")
                return 1
            elif r == -4:
                print("Member has fines")
                return 1
            else:
                print("Borrowed, loan " + str(r[0]) + ", return until " + utils.format_date(r[1]))
        elif cmd == "return":
            r = m.process(int(args[1]), None, False)
            if r == -1:
                print("Not found")
                return 1
            if r > 0:
                print("Returned, fine: " + str(round(r, 2)))
            else:
                print("Returned")
        elif cmd == "search":
            for b in m.search(args[1]):
                print(str(b[0]) + " " + b[1] + " - " + b[2])
        elif cmd == "report":
            if len(args) > 2 and args[2] == "csv":
                print(make_report(m, args[1], True))
            else:
                print(make_report(m, args[1]))
        else:
            print("Unknown command")
            return 1
    except Exception as e:
        print("Something went wrong")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
