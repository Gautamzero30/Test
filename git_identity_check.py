#!/usr/bin/env python3
"""Verify that Git will use the expected author and committer email."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

IDENTITY_PATTERN = re.compile(r"^(?P<name>.+) <(?P<email>[^<>]+)> \d+ [+-]\d{4}$")

@dataclass(frozen=True)
class GitIdentity:
    name: str
    email: str


class GitCommandError(RuntimeError):
    """Raised when Git cannot provide a usable identity."""


def git_output(repository: Path, *arguments: str) -> str:
    try:
        result = subprocess.run(
            ["git", *arguments], cwd=repository, check=True, capture_output=True, text=True
        )
    except (OSError, subprocess.CalledProcessError) as error:
        detail = getattr(error, "stderr", None)
        detail = detail.strip() if detail else str(error)
        command = " ".join(("git", *arguments))
        raise GitCommandError(f"{command} failed: {detail}") from error
    return result.stdout.strip()


def parse_identity(value: str) -> GitIdentity:
    match = IDENTITY_PATTERN.fullmatch(value)
    if match is None:
        raise GitCommandError(f"Unexpected Git identity format: {value!r}")
    return GitIdentity(name=match.group("name"), email=match.group("email"))


def current_identity(repository: Path, variable: str) -> GitIdentity:
    return parse_identity(git_output(repository, "var", variable))


def check_identities(repository: Path, expected_email: str) -> bool:
    checks = (
        ("author", "GIT_AUTHOR_IDENT"),
        ("committer", "GIT_COMMITTER_IDENT"),
    )
    matches = True
    for label, variable in checks:
        identity = current_identity(repository, variable)
        matches_email = identity.email.casefold() == expected_email.casefold()
        result = "OK" if matches_email else "MISMATCH"
        print(f"{label}: {identity.email} [{result}]")
        matches = matches and matches_email
    return matches


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check the author and committer emails Git will use.")
    parser.add_argument("--email", required=True, help="Email verified on the Git hosting account.")
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Repository directory to inspect.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    expected_email = arguments.email.strip()
    if not expected_email:
        print("Expected email must not be empty.", file=sys.stderr)
        return 2
    repository = arguments.repo.expanduser().resolve()
    if not repository.is_dir():
        print(f"Repository directory does not exist: {repository}", file=sys.stderr)
        return 2

    try:
        matches = check_identities(repository, expected_email)
    except GitCommandError as error:
        print(error, file=sys.stderr)
        return 2
    if not matches:
        print("Set Git's user.email to the verified address before committing.", file=sys.stderr)
        return 1
    print("Both Git identities match the verified email.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
