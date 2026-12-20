"""Create a local work branch without updating existing refs."""

import argparse
import re
import subprocess


BRANCH_TYPES = (
    "feature",
    "fix",
    "hotfix",
    "refactor",
    "experiment",
    "docs",
    "test",
    "chore",
    "release",
)


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf8").strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--base", default="main")
    args = parser.parse_args()
    branch_type, _, name = args.name.partition("/")
    if branch_type not in BRANCH_TYPES or not re.fullmatch(r"[a-z0-9]+(?:[._-][a-z0-9]+)*", name):
        allowed = ", ".join(f"{kind}/" for kind in BRANCH_TYPES)
        parser.error(f"Expected <type>/<name> with a lowercase name and one of: {allowed}")
    if branch_type == "hotfix" and args.base != "main":
        parser.error("Expected main as the base for a hotfix/ branch")
    if subprocess.run(
        ["git", "check-ref-format", "--branch", args.name], check=False, capture_output=True
    ).returncode:
        parser.error("Invalid Git branch name")
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()
    if args.base not in refs:
        parser.error("Expected existing local base branch")
    if git("ls-files", "-u"):
        parser.error("Unresolved conflicts")
    taken = {item.lower() for item in refs}
    name = args.name
    suffix = 2
    while name.lower() in taken:
        name = f"{args.name}-{suffix:02}"
        suffix += 1
    git("switch", "--no-guess", "-c", name, "refs/heads/" + args.base)
    if git("branch", "--show-current") != name:
        raise SystemExit("Branch changed in another session")
    print(name)


if __name__ == "__main__":
    main()
