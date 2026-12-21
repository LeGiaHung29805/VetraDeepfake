"""Create a grouped local branch, never update an existing ref."""

import argparse
import re
import subprocess

TYPES = "feature|experiment|fix|hotfix|refactor|test|docs|chore|release"
NAME = rf"(?:{TYPES})/[a-z][a-z0-9]*-[a-z0-9]+(?:[._-][a-z0-9]+)*"


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf8").strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--base", help="Existing local base (develop if available, otherwise main)")
    args = parser.parse_args()
    if not re.fullmatch(NAME, args.name):
        parser.error("Expected <type>/<scope>-<description> (for example feature/agent-session-api)")
    if subprocess.run(
        ["git", "check-ref-format", "--branch", args.name], check=False, capture_output=True
    ).returncode:
        parser.error("Invalid Git branch name")
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()
    base = args.base or ("develop" if "develop" in refs else "main")
    if base not in refs:
        parser.error("Expected existing local base branch")
    if git("ls-files", "-u"):
        parser.error("Unresolved conflicts")
    prefix = "origin/"
    remote = git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin").splitlines()
    taken = {item.lower() for item in refs + [ref.removeprefix(prefix) for ref in remote]}
    name = args.name
    suffix = 2
    while name.lower() in taken:
        name = f"{args.name}-{suffix:02}"
        suffix += 1
    git("switch", "--no-guess", "-c", name, "refs/heads/" + base)
    if git("branch", "--show-current") != name:
        raise SystemExit("Branch changed in another session")
    print(name)


if __name__ == "__main__":
    main()
