"""Fail when pyproject.toml does not increase the package version over a git ref."""

from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

SEMVER_PATTERN = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+(?P<buildmetadata>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


@dataclass(frozen=True, slots=True)
class SemVer:
    major: int
    minor: int
    patch: int
    prerelease: tuple[str, ...] | None = None
    buildmetadata: str | None = None

    @classmethod
    def parse(cls, version: str) -> SemVer:
        first_number = next(
            (index for index, character in enumerate(version) if character.isdigit()),
            None,
        )
        if first_number is None:
            raise ValueError(f"Version {version!r} is not valid SemVer")

        match = SEMVER_PATTERN.fullmatch(version[first_number:])
        if match is None:
            raise ValueError(f"Version {version!r} is not valid SemVer")
        prerelease = match.group("prerelease")
        return cls(
            major=int(match.group("major")),
            minor=int(match.group("minor")),
            patch=int(match.group("patch")),
            prerelease=tuple(prerelease.split(".")) if prerelease else None,
            buildmetadata=match.group("buildmetadata"),
        )

    def has_lower_precedence_than(self, other: SemVer) -> bool:
        core = (self.major, self.minor, self.patch)
        other_core = (other.major, other.minor, other.patch)
        if core != other_core:
            return core < other_core
        # For equal core versions, a stable release outranks any prerelease.
        if self.prerelease is None:
            return False
        if other.prerelease is None:
            return True

        # The first unequal prerelease identifier determines precedence.
        for identifier, other_identifier in zip(self.prerelease, other.prerelease, strict=False):
            if identifier == other_identifier:
                continue
            numeric = identifier.isdigit()
            other_numeric = other_identifier.isdigit()
            # Numeric identifiers compare numerically, and rank below nonnumeric identifiers.
            if numeric and other_numeric:
                return int(identifier) < int(other_identifier)
            if numeric != other_numeric:
                return numeric
            # Nonnumeric identifiers compare lexically using ASCII ordering.
            return identifier < other_identifier
        # When all shared identifiers match, the shorter list ranks lower.
        return len(self.prerelease) < len(other.prerelease)


def read_version(contents: bytes) -> str:
    project = tomllib.loads(contents.decode())["project"]
    version = project.get("version")
    if not isinstance(version, str):
        raise ValueError("pyproject.toml must define a string project.version")
    return version


def parse_version(version: str) -> SemVer:
    return SemVer.parse(version)


def is_newer(current: str, base: str) -> bool:
    return parse_version(base).has_lower_precedence_than(parse_version(current))


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_version.py <base-ref>", file=sys.stderr)
        return 2

    base_ref = sys.argv[1]
    base_contents = subprocess.run(
        ["git", "show", f"{base_ref}:pyproject.toml"],
        check=True,
        capture_output=True,
    ).stdout
    base_version = read_version(base_contents)
    current_version = read_version(Path("pyproject.toml").read_bytes())
    package_version = re.search(
        r'^__version__ = "([^"]+)"$',
        Path("src/webhook_bridge/__init__.py").read_text(),
        re.MULTILINE,
    )
    if package_version is None or package_version.group(1) != current_version:
        print("pyproject.toml and package __version__ must match.", file=sys.stderr)
        return 1
    if not is_newer(current_version, base_version):
        print(f"Version must be greater than {base_version}.", file=sys.stderr)
        return 1

    print(f"Version changed from {base_version} to {current_version}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
