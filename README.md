# Community Library Management System

**Student:** YOUR FULL NAME
**Group:** YOUR GROUP NUMBER

A command-line library system: titles and copies, members (Standard and Student), loans, renewals, reservation queues and fines.

## Install
Python 3.10 or newer. The program itself needs no extra packages. For tests:

    pip install -r requirements-dev.txt

## Configure
Nothing is required. `--db FILE` chooses the database (default `library.db`); `--date YYYY-MM-DD` sets "today" for demonstrations. Lending rules are in `src/library/policy.py`.

## Run
From the project folder.

Linux or macOS: `export PYTHONPATH=src`
Windows PowerShell: `$env:PYTHONPATH="src"`

    python -m library add-book 9780441013593 "Dune" "Frank Herbert" --copies 2
    python -m library add-member "Aysel" aysel@example.com --type student
    python -m library search dune
    python -m library borrow 1 1
    python -m library renew 1
    python -m library return 1

Other commands: `add-copy`, `set-type`, `reserve`, `cancel`, `balance`, `pay`, `overdue`, `lost`, `found`, `withdraw`. Use `python -m library -h` for the list.

## Test
    python scripts/run_tests.py

`python scripts/build_reports.py` regenerates the test report and traceability matrix.

## Documents (`docs/`)
Requirements, models, test plan and report, traceability matrix, reflection, change request, code review checklist and task board. PDF copies are in `docs/pdf/`.
