"""Create a fresh numbered local branch, never update an existing ref."""

import argparse
import re
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf8").strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--base", default="main")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{3}-[a-z0-9]+(?:-[a-z0-9]+)*", args.name):
        parser.error("Expected NNN-feature-name")
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()
    if args.base not in refs:
        parser.error("Expected existing local base branch")
    if git("ls-files", "-u"):
        parser.error("Unresolved conflicts")
    taken = {item.lower() for item in refs}
    name = args.name
    suffix = 2
    while name in taken:
        name = f"{args.name}-{suffix:02}"
        suffix += 1
    git("switch", "--no-guess", "-c", name, "refs/heads/" + args.base)
    if git("branch", "--show-current") != name:
        raise SystemExit("Branch changed in another session")
    print(name)


if __name__ == "__main__":
    main()
