"""Run the tests, then regenerate the test report and traceability matrix from the results."""
import json
import re
import subprocess
import sys
from pathlib import Path

run = subprocess.run([sys.executable, "-m", "pytest", "-q", "--cov=library",
                      "--cov-report=term-missing"], capture_output=True, text=True)
cases = sorted(json.loads(Path("results.json").read_text()), key=lambda c: int(c["tc"][3:]))
coverage = run.stdout[run.stdout.index("Name "):run.stdout.rindex("TOTAL")]
total = re.search(r"^TOTAL.*$", run.stdout, re.M).group(0)
passed = sum(c["passed"] for c in cases)


def cell(text):
    return str(text).replace("|", "\\|")


report = ["# Test Plan and Test Report", Path("docs/test-plan.md").read_text(),
          "## Results", f"**{passed} of {len(cases)} test cases passed.**", "",
          "| ID | Req | Technique | Input | Expected | Actual | Result |", "|---|---|---|---|---|---|---|"]
report += [f"| {c['tc']} | {c['req']} | {c['technique']} | {cell(c['input'])} | {cell(c['expected'])}"
           f" | {cell(c['actual'])} | {'Pass' if c['passed'] else 'FAIL'} |" for c in cases]
report += ["", "## Code coverage", "```", coverage + total, "```",
           "Coverage shows which lines ran during the tests. It does not show that the results were "
           "checked, that all input values or orders of actions were tried, or that the requirements "
           "are right. Several defects below (for example D-05 and D-08) were in code or rules that "
           "looked covered. The uncovered lines are mostly rare error branches and `__main__.py`, "
           "which runs only in a separate process that coverage does not follow.",
           "", Path("docs/defect-log.md").read_text()]
Path("docs/test-report.md").write_text("\n".join(report))

# requirement: (use case, design elements, code)
TRACE = {
    "FR-01": ("UC01", "LibraryService, Repository", "service.add_book, add_copy"),
    "FR-02": ("UC02", "LibraryService", "service.register_member"),
    "FR-03": ("UC03", "LibraryService", "service.search"),
    "FR-04": ("UC04", "LoanPolicy, CopyStatus", "service.borrow, policy.due_date"),
    "FR-05": ("UC04", "LoanPolicy", "service.borrow"),
    "FR-06": ("UC04, UC06", "LoanPolicy", "service._check_not_blocked"),
    "FR-07": ("UC05", "LibraryService, CopyStatus", "service.return_copy"),
    "FR-08": ("UC05", "LoanPolicy", "policy.fine"),
    "FR-09": ("UC06", "LoanPolicy", "service.renew"),
    "FR-10": ("UC06", "LibraryService", "service.renew"),
    "FR-11": ("UC07", "LibraryService", "service.reserve"),
    "FR-12": ("UC04, UC05", "CopyStatus", "service._offer_to_queue, borrow"),
    "FR-13": ("UC12", "LoanPolicy", "service.expire_holds"),
    "FR-14": ("UC08", "LibraryService", "service.cancel_reservation"),
    "FR-15": ("UC09", "LibraryService", "service.pay_fine, cli.to_qepik"),
    "FR-16": ("UC11", "LibraryService", "service.overdue"),
    "FR-17": ("UC10", "CopyStatus", "service.mark_lost, mark_found"),
    "FR-18": ("UC10", "CopyStatus", "service.withdraw, states"),
    "FR-19": ("-", "-", "not implemented (Could)"),
    "FR-20": ("-", "-", "not implemented (Won't)"),
    "FR-21": ("UC02", "MemberType", "service.register_member, repository._migrate"),
    "FR-22": ("UC04, UC05", "LoanPolicy (Strategy)", "policy.POLICIES"),
    "FR-23": ("UC13", "MemberType", "service.set_member_type"),
    "NFR-01": ("UC03", "Repository", "service.search"),
    "NFR-02": ("all", "Repository", "repository.transaction"),
    "NFR-03": ("UC03", "Repository", "service.search, repository"),
    "NFR-04": ("all", "CLI, Parser", "cli.main, cli.Parser"),
    "NFR-05": ("UC11", "LibraryService", "service.overdue, cli.execute"),
    "NFR-06": ("all", "all modules", "standard library only"),
    "NFR-07": ("all", "all modules", "tests/"),
}
required = set(re.findall(r"^\| ((?:N)?FR-\d\d) \|", Path("docs/requirements.md").read_text(), re.M))
assert required == set(TRACE), required ^ set(TRACE)
unknown = {c["tc"] for c in cases if c["req"] not in required}

lines = ["# Traceability Matrix", "",
         "| Requirement | Use case | Design (class diagram) | Code | Test cases |",
         "|---|---|---|---|---|"]
untested = []
for req, (uc, design, code) in TRACE.items():
    ids = [c["tc"] for c in cases if c["req"] == req]
    if not ids:
        untested.append(req)
    lines.append(f"| {req} | {uc} | {design} | {code} | {', '.join(ids) or '**none**'} |")
lines += ["", "Sequence diagrams are numbered like the use cases (UC04 is shown in diagram UC04).",
          "", "## Gaps", f"- **Requirements without a test case:** {', '.join(untested)}.",
          "  FR-19 and FR-20 are not implemented. NFR-06 was checked by running the whole suite on "
          "Python 3.10 and 3.13. NFR-07 is checked by the coverage run.",
          f"- **Test cases without a requirement:** {', '.join(sorted(unknown)) or 'none'}."]
Path("docs/traceability.md").write_text("\n".join(lines) + "\n")
print(f"{passed}/{len(cases)} passed; {total}")
