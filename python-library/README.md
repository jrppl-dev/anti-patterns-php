# Library

A small command line app for a neighbourhood library: members borrow books, return them and pay fines for late ones. Python 3.11 or later, no packages to install.

## Run
From this folder:
- `python3 main.py add-book "Dune" "Frank Herbert" scifi`
- `python3 main.py add-member "Ana" ana@example.com student`
- `python3 main.py borrow 1 1` (member id, book id)
- `python3 main.py return 1` (loan id)
- `python3 main.py search dune`
- `python3 main.py report loans` (or `fines`, `popular`), add `csv` for CSV

Data is kept in `library.db`. Set `LIBRARY_DB` to use another file.

## Rules
- Students keep a book for 21 days, teachers for 60, everyone else for 14.
- Students may have 3 books at once, teachers 10, everyone else 2.
- A late book costs 0.20 a day, at most 10.00. Teachers pay nothing.

## Tests
`python3 -m unittest`
