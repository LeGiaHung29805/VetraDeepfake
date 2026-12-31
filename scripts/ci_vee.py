"""D10. Execute from the checkout root with python -m scripts.ci_vee.

Only bounded, structured observations leave the runner. No raw pytest output,
environment values, browser contents, or JUnit files are uploaded.
"""

import collections
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OR24 = "specs/agent/001-agent-orchestration/review-24.md"
APPROVED = "b93113cbe24623c8090892dd5095c46e178e004f"
APPROVED_ANSWERS = "3ca57251b34828781e5c02a34ffbcb5d4b0881f5c769efeb449e96159d31697d"
LOCK = "scripts/ci_cases.json"
G2 = [
    "tests/contracts",
    *(
        f"backend/tests/test_{name}.py"
        for name in (
            "migrations",
            "identity_consent",
            "foundation",
            "foundation_http",
            "access_projections",
            "knowledge_workflow",
            "retention",
        )
    ),
]
G4 = [
    "backend/tests/test_browser.py",
    "backend/tests/test_context_browser.py",
    "backend/tests/test_rag_browser.py",
]
ROLES = ("migrate", "app", "worker", "purge")
CASE = re.compile(r"test_vee_or24\.py::test_scenario\[([A-F][1-4])\]$")
EXPECTED = {f"{c}{n}" for c in "ABCDEF" for n in range(1, 5)}
ALL = ("G1", "G2", "G3", "G4")
LIMIT = 10 * 1024 * 1024


def output(*cmd):
    return subprocess.check_output(cmd, text=True, encoding="utf8").strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(paths):
    return digest(
        json.dumps(
            {str(p): digest(p.read_bytes()) for p in sorted(paths)}, sort_keys=True
        ).encode()
    )


def scope(paths):
    return ALL[:1] if paths and all(p.endswith(".md") for p in paths) else ALL


def changed(base):
    if not re.fullmatch("[a-f0-9]{40}", base) or not int(base, 16):
        return []
    try:
        # --no-renames includes both sides. A NUL delimiter handles spaces and newlines.
        raw = subprocess.check_output(
            ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"]
        )
        return [os.fsdecode(p) for p in raw.split(b"\0") if p]
    except subprocess.CalledProcessError:
        return []


def approved_rows(text):
    # Result columns and surrounding prose may change without changing the test oracle.
    rows = {}
    for line in text.splitlines():
        if re.match(r"^\| [A-F][1-4] \|", line):
            fields = [v.strip() for v in line.split("|")[1:7]]
            if fields[0] in rows:
                raise ValueError("DUPLICATE_OR24_ID")
            rows[fields[0]] = fields[1:]
    if set(rows) != EXPECTED:
        raise ValueError("MISSING_OR24_ID")
    return rows


def check_baseline():
    # Keep the approved digest even after a squash merge removes the original commit.
    rows = approved_rows(Path(OR24).read_text(encoding="utf8"))
    key = digest(json.dumps(rows, sort_keys=True).encode())
    if key != APPROVED_ANSWERS:
        raise ValueError("UNREVIEWED_OR24_CHANGE")
    return key


def check_docs():
    files = (
        list(Path("specs/agent").glob("review*.md"))
        + [
            Path(OR24).parent / name
            for name in (
                "orchestrator.md",
                "implementation-review.md",
                "contracts/orchestrator-local.md",
                "review-24.md",
            )
        ]
        + [
            Path("specs/agent/005-agent-knowledge-base/retrieval-contract.md"),
            Path("specs/agent/006-agent-response-templates/generation-contract.md"),
            Path("specs/operations/001-operations-acceptance/vee-ci.md"),
        ]
    )
    for p in files:
        text = p.read_text(encoding="utf8")
        for link in re.findall(r"\]\(([^\s)]+)\)", text):
            if ":" not in link and not (p.parent / link.partition("#")[0]).exists():
                raise ValueError("BROKEN_REVIEW_LINK")
    contract = (Path(OR24).parent / "contracts/orchestrator-local.md").read_text(
        encoding="utf8"
    )
    if re.findall(r"^\| OR-A(\d\d) ", contract, re.MULTILINE) != [
        f"{n:02}" for n in range(1, 29)
    ]:
        raise ValueError("INVALID_OR_GROUPS")


def check_export():
    # The exporter resolves destinations relative to its own location.
    with tempfile.TemporaryDirectory() as tmp:
        scripts = Path(tmp) / "scripts"
        scripts.mkdir()
        source = Path("scripts/export_backend_contracts.py")
        script = scripts / source.name
        shutil.copyfile(source, script)
        targets = [
            Path(f"specs/backend/{folder}/contracts")
            for folder in (
                "008-system-monitoring",
                "009-backend-foundation",
            )
        ]
        for folder in targets:
            shutil.copytree(folder, Path(tmp) / folder)
        subprocess.run(
            [sys.executable, str(script)],
            check=True,
            env={
                **os.environ,
                "PYTHONPATH": str(ROOT),
                # The exporter constructs an engine but never connects.
                "VETRA_TEST_APP_URL": "postgresql+psycopg://vetra_test_app:unused@127.0.0.1:1/vetra_test",
            },
        )
        for folder in targets:

            def snapshot(base):
                return {
                    p.relative_to(base): (
                        json.loads(p.read_bytes())
                        if p.suffix == ".json"
                        else p.read_bytes()
                    )
                    for p in base.rglob("*")
                    if p.is_file()
                }

            if snapshot(Path(tmp) / folder) != snapshot(folder):
                raise ValueError("OPENAPI_DRIFT")


def preflight():
    from backend.app.storage.db import url

    # Require explicit URLs before connecting to any DB, never use local.env.
    if any(not os.getenv(f"VETRA_TEST_{role.upper()}_URL") for role in ROLES):
        raise ValueError("MISSING_ROLE")
    urls = [url(role, test=True) for role in ROLES]
    if any(u.host != "127.0.0.1" or u.port != 55432 for u in urls):
        raise ValueError("INVALID_TEST_CLUSTER")
    return urls


def check_environment():
    from sqlalchemy import create_engine

    for u in preflight():
        with create_engine(u, connect_args={"connect_timeout": 5}).connect() as conn:
            who = conn.exec_driver_sql(
                "select current_user, current_database(), current_setting('is_superuser')"
            ).one()
            if tuple(who) != (u.username, "vetra_test", "off"):
                raise ValueError("INVALID_ROLE")
            postgres = conn.exec_driver_sql("show server_version_num").scalar_one()
    if os.getenv("VETRA_BROWSER_TEST") != "1":
        raise ValueError("BROWSER_DISABLED")
    chromium = output(
        "node",
        "-e",
        "const {chromium}=require('./frontend/node_modules/playwright');"
        "(async()=>{let b=await chromium.launch(); console.log(b.version()); await b.close()})()",
    )
    if not re.fullmatch(r"\d+(\.\d+)+", chromium):
        raise ValueError("INVALID_BROWSER")
    return {"postgres": int(postgres), "chromium": chromium}


def check_p95(rounds):
    # For the separate measurement machine, never substitute CI timing.
    return len(rounds) == 3 and all(
        count == 160 and base > 0 and new > 0 and new * 100 <= base * 110
        for count, base, new in rounds
    )


def targets():
    vee = sorted(
        p.as_posix()
        for p in Path("backend/tests").glob("test_vee*.py")
        if not p.name.endswith("_benchmark.py")
    )
    context = sorted(
        p.as_posix() for p in Path("scripts/vee_context").glob("test_*.py")
    )
    return [*G2, *vee, *context, *G4]


def group(node):
    path = node.split("::", 1)[0]
    if path in G4:
        return "G4"
    return (
        "G3"
        if path.startswith(("backend/tests/test_vee", "scripts/vee_context/test_"))
        else "G2"
    )


def inventory(nodes):
    per_file = collections.defaultdict(list)
    scenarios = []
    for node in nodes:
        path, case = node.split("::", 1)
        per_file[path].append(case)
        if match := CASE.search(node):
            scenarios.append(match[1])
    if (
        len(set(nodes)) != len(nodes)
        or set(scenarios) != EXPECTED
        or len(scenarios) != 24
    ):
        raise ValueError("INVALID_CASE_INVENTORY")
    return {
        p: {"count": len(ids), "keys": digest("\n".join(sorted(ids)).encode())}
        for p, ids in sorted(per_file.items())
    }


def checked_lock(base):
    locked = json.loads(Path(LOCK).read_text())
    # When upgrading CI, the pre-existing file inventory remains authoritative.
    if base != "0" * 40 and output("git", "ls-tree", base, "--", LOCK):
        previous = json.loads(output("git", "show", f"{base}:{LOCK}"))
        if any(locked.get(p) != entry for p, entry in previous.items()):
            raise ValueError("CASE_LOCK_REVIEW_REQUIRED")
    return locked


def check_inventory(nodes, locked):
    actual = inventory(nodes)
    if actual != locked:
        raise ValueError("CASE_LOCK_MISMATCH")


def verify(report, sha):
    if report["sha"] != sha or report["status"] != "PASS":
        return False
    return all(report["groups"].get(g) == "PASS" for g in report["required"])


def safe_json(report):
    # Structured data only. Never include an exception string or captured output.
    data = json.dumps(report, sort_keys=True).encode()
    if re.search(
        rb"(?:postgres(?:ql)?(?:\+psycopg)?://|bearer |private-.*?-canary|"
        rb"api[_-]?key|password|\"(?:prompt|refs|dsn|token)\"\s*:)",
        data,
        re.IGNORECASE,
    ):
        raise ValueError("REDACTION_FAILED")
    if len(data) > LIMIT:
        raise ValueError("REPORT_TOO_LARGE")
    return data


def browser_failure(node, captured):
    """Extract fixed codes and at most two source lines, never a stack or page text."""
    case = node.partition("::")[2]
    if case in {"test_vee_v2_website[simulated]", "test_vee_v2_website[authorized]"}:
        name, script = "VEE", "vee-v2.mjs"
    elif case == "test_vee_context_website":
        name, script = "CONTEXT", "vee-revision.mjs"
    elif case == "test_knowledge_workflow_website":
        name, script = "KB", "knowledge-workflow.mjs"
    else:
        return "ASSERTION_OR_TEARDOWN"
    path = ROOT / "frontend" / "tests" / script
    locations = "|".join(re.escape(x) for x in (str(path), path.as_uri()))
    # Playwright prints both named helpers and top-level awaits. The second
    # location identifies which call to a shared helper failed.
    tail = captured[-16384:]
    lines = re.findall(
        rf"(?m)^[ \t]+at (?:async )?(?:[^\r\n(]{{1,140}} \()?(?:{locations})"
        r":([1-9][0-9]{0,3}):[0-9]{1,4}\)?(?: \{)?\r?$",
        tail,
    )
    if not lines:
        return "ASSERTION_OR_TEARDOWN"
    kind = "ERROR"
    if "ERR_ASSERTION" in tail:
        kind = "ASSERT"
    elif "TimeoutError" in tail or re.search(r"Timeout [0-9]+ms exceeded", tail):
        kind = "TIMEOUT"
    return f"G4_{name}_{kind}" + "".join(f"_L{n}" for n in lines[:2])


class Results:
    """Track all test phases including blocked setup, teardown errors and skips."""

    def __init__(self):
        self.nodes = []
        self.events = collections.defaultdict(list)
        self.browser_reasons = {}

    def pytest_collection_finish(self, session):
        self.nodes = [item.nodeid for item in session.items]

    def pytest_runtest_logreport(self, report):
        self.events[report.nodeid].append(
            (report.when, report.outcome, report.duration)
        )
        if report.outcome == "failed" and group(report.nodeid) == "G4":
            if report.when == "call":
                self.browser_reasons[report.nodeid] = browser_failure(
                    report.nodeid, report.capstderr
                )
            elif report.when == "teardown":
                self.browser_reasons.setdefault(report.nodeid, "G4_TEARDOWN")

    def summarize(self, report):
        for g in ALL[1:]:
            ids = [node for node in self.nodes if group(node) == g]
            states = []
            for node in ids:
                events = self.events[node]
                actual = [(step, status) for step, status, _ in events]
                status = "PASS"
                if ("call", "failed") in actual or ("teardown", "failed") in actual:
                    status = "FAIL"
                elif actual != [
                    ("setup", "passed"),
                    ("call", "passed"),
                    ("teardown", "passed"),
                ]:
                    status = "BLOCKED"
                states.append(status)
                match = CASE.search(node)
                key = match[1] if match else None
                level = {"G2": "BACKEND", "G3": "VEE", "G4": "BROWSER"}[g]
                if key:
                    level = {"C4": "CONTRACT", "E2": "RULE", "E4": "RULE"}.get(
                        key, "HTTP"
                    )
                report["cases"].append(
                    {
                        "key": digest(node.encode()),
                        "scenario": key,
                        "level": level,
                        "requirement": "OR-A23" if key else "CI-03",
                        "group": g,
                        "expected": "PASS",
                        "actual": status,
                        "duration_ms": round(sum(t for _, _, t in events) * 1000),
                        "reason": "CHECKED"
                        if status == "PASS"
                        else (
                            self.browser_reasons.get(node, "ASSERTION_OR_TEARDOWN")
                            if status == "FAIL"
                            else "INCOMPLETE"
                        ),
                    }
                )
                if status != "PASS":
                    print(
                        g,
                        status,
                        Path(node.split("::")[0]).name,
                        digest(node.encode())[:12],
                        report["cases"][-1]["reason"],
                    )
            report["groups"][g] = (
                "FAIL"
                if "FAIL" in states
                else ("BLOCKED" if not states or "BLOCKED" in states else "PASS")
            )
            report["counts"][g] = dict(collections.Counter(states))


def run_tests(report, collect=False):
    import pytest

    results = Results()
    args = [
        "-c",
        "backend/pyproject.toml",
        "--rootdir=.",
        "-q",
        "--tb=no",
        "--no-header",
        "--disable-warnings",
        "--show-capture=no",
        *targets(),
    ]
    if collect:
        args = args[:3] + ["--collect-only", "-p", "no:terminal", *targets()]
    code = pytest.main(args, plugins=[results])
    if collect:
        if code:
            raise ValueError("COLLECTION_ERROR")
        return inventory(results.nodes)
    results.summarize(report)
    check_inventory(results.nodes, checked_lock(report["base"]))
    if code:
        raise ValueError("TEST_ERRORS")


def report_path():
    return Path(os.environ["VEE_CI_REPORT"])


def write_report(report):
    data = safe_json(report)
    report_path().write_bytes(data)


def plan():
    from scripts.vee_context.eval_v2.audit import invalidate

    sha = output("git", "rev-parse", "HEAD")
    base = os.getenv("VEE_BASE", "")
    head = os.getenv("VEE_HEAD") or sha
    if not re.fullmatch("[a-f0-9]{40}", head) or not re.fullmatch("[a-f0-9]{40}", base):
        raise ValueError("MISSING_SHA")
    # A follow-up docs push must not turn a mixed feature branch into a G1-only run.
    if os.environ["GITHUB_EVENT_NAME"] == "push" and os.getenv(
        "GITHUB_REF_NAME"
    ) not in {"main", "develop"}:
        try:
            base = output("git", "merge-base", "HEAD", "origin/develop")
        except subprocess.CalledProcessError:
            base = "0" * 40
    paths = changed(base)
    required = scope(paths)
    print("Required:", *required)
    with open(os.environ["GITHUB_OUTPUT"], "a") as fp:
        print(f"full={str(required == ALL).lower()}", file=fp)
    data = {
        "schema": 1,
        "utc": dt.datetime.now(dt.UTC).isoformat(),
        "sha": sha,
        "base": base,
        "head": head,
        "event": os.environ["GITHUB_EVENT_NAME"],
        "run": int(os.environ["GITHUB_RUN_ID"]),
        "attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
        "environment": {
            "os": platform.system(),
            "runner": os.getenv("ImageVersion"),
            "python": platform.python_version(),
            "node": output("node", "--version"),
            "npm": output("npm.cmd" if os.name == "nt" else "npm", "--version"),
            "uv": output("uv", "--version"),
        },
        "reviewer": "PENDING_INDEPENDENT_REVIEW",
        "revalidate": invalidate(paths) if paths else ["ALL"],
        "previous_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]) - 1 or None,
        "inputs": {
            "locked": manifest(
                [Path("backend/uv.lock"), Path("frontend/package-lock.json")]
            ),
            "policy": manifest(
                [
                    Path(__file__).relative_to(ROOT),
                    Path(LOCK),
                    Path(".github/workflows/check.yml"),
                ]
            ),
            "contracts": manifest(Path("specs").glob("**/contracts/*.json")),
            "fixtures": manifest(Path("specs/agent").glob("*/samples/*.json")),
            "vee": manifest(Path("backend/app/vee").glob("*.py")),
            "context_lab": manifest(
                [
                    *Path("scripts/vee_context").rglob("*.py"),
                    Path("scripts/vee_context/quota-release.json"),
                ]
            ),
            "tests": manifest(
                [
                    *Path("backend/tests").glob("test_vee*.py"),
                    Path("backend/tests/fixtures/vee_context_cases.py"),
                    *Path("scripts/vee_context").glob("test_*.py"),
                ]
            ),
            "browser_tests": manifest(
                [*map(Path, G4), *Path("frontend/tests").glob("*.mjs")]
            ),
            "requested": "FIXTURE_ONLY",
            "effective": "NOT_RUN",
            "approved": APPROVED,
            "seed": 0,
            "order": "pytest-declared",
        },
        "review_policy_diff": not paths
        or any(
            p.startswith(
                (
                    ".github/",
                    "scripts/ci_",
                    "scripts/vee_context/",
                    "backend/tests/",
                    "frontend/tests/",
                    "specs/agent/",
                )
            )
            for p in paths
        ),
        "required": required,
        "status": "BLOCKED",
        "groups": {g: "BLOCKED" if g in required else "NOT_RUN" for g in ALL},
        "counts": {},
        "cases": [],
        "performance": "NOT_RUN",
    }
    write_report(data)


def main(stage):
    if stage == "plan":
        return plan()
    if stage == "inventory":
        print(json.dumps(run_tests({}, collect=True), indent=2))
        return
    report = json.loads(report_path().read_bytes())
    sha = output("git", "rev-parse", "HEAD")
    if sha != report["sha"]:
        raise ValueError("STALE_SHA")
    if stage == "contracts":
        check_docs()
        report["inputs"]["answers"] = check_baseline()
        check_export()
        report["groups"]["G1"] = "PASS"
    elif stage == "test":
        report["environment"].update(check_environment())
        report["inputs"]["effective"] = "LOOPBACK_FIXTURE"
        try:
            run_tests(report)
        finally:
            write_report(report)
    elif stage == "summary":
        passed = os.environ["VEE_PREVIOUS"] == "success" and all(
            report["groups"][g] == "PASS" for g in report["required"]
        )
        report["status"] = (
            "PASS"
            if passed
            else ("FAIL" if "FAIL" in report["groups"].values() else "BLOCKED")
        )
        write_report(report)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as fp:
            print("## Vee D10", report["status"], "\n", file=fp)
            print("SHA", sha, "\n", file=fp)
            for g in ALL:
                print("-", g, report["groups"][g], report["counts"].get(g, ""), file=fp)
            if report["groups"]["G3"] == "PASS":
                print(
                    "\nOR-A23 · 21 HTTP, E2/E4 rule only and C4 contract only. "
                    "C4 HTTP/UI is BLOCKED. F4 is an expected rejection.",
                    file=fp,
                )
            if report["review_policy_diff"]:
                print(
                    "\nReview changes to gates, tests and specs independently.", file=fp
                )
            print(
                "\nP95 and OR-T4 acceptance require separate local evidence.", file=fp
            )
        with open(os.environ["GITHUB_OUTPUT"], "a") as fp:
            print("safe=true", file=fp)
        if not verify(report, sha):
            raise SystemExit(1)
    else:
        raise ValueError("UNKNOWN_STAGE")
    write_report(report)


if __name__ == "__main__":
    main(sys.argv[1])
