from __future__ import annotations

import pytest

from scripts.check_version import SemVer, is_newer, parse_version


@pytest.mark.unit
@pytest.mark.parametrize(
    ("current", "base", "expected"),
    [
        ("0.2.0", "0.1.9", True),
        ("1.0.0", "1.0.0-rc.1", True),
        ("1.0.0-alpha.3", "1.0.0-alpha.2", True),
        ("1.0.0-alpha.2", "1.0.0-alpha.10", False),
        ("1.0.0-alpha.1", "1.0.0-alpha", True),
        ("1.0.0-alpha", "1.0.0", False),
        ("v1.0.0", "release-0.9.9", True),
        ("v1.0.0+build.2", "1.0.0+build.1", False),
        ("0.1.0", "0.1.0", False),
        ("0.1.0", "0.2.0", False),
    ],
)
def test_is_newer_compares_semantic_versions(current: str, base: str, expected: bool) -> None:
    assert is_newer(current, base) is expected


@pytest.mark.unit
def test_parse_version_extracts_semver_fields() -> None:
    assert parse_version("release-v2.4.1-rc.3+build.7") == SemVer(
        major=2,
        minor=4,
        patch=1,
        prerelease=("rc", "3"),
        buildmetadata="build.7",
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "version",
    [
        "1.0.0",
        "0.0.4",
        "1.2.3-alpha",
        "1.2.3-alpha.1",
        "1.2.3-x.7.z.92",
        "1.2.3+build.1",
        "1.2.3-beta+exp.sha.5114f85",
        "1.2.3+21AF26D3----117B344092BD",
        "v1.2.3",
        "release-1.2.3",
    ],
)
def test_parse_version_accepts_semver_regex_examples(version: str) -> None:
    assert isinstance(parse_version(version), SemVer)


@pytest.mark.unit
@pytest.mark.parametrize(
    "version",
    [
        "",
        "release",
        "1",
        "1.2",
        "1.2.3.4",
        "01.0.0",
        "1.02.0",
        "1.0.03",
        "1.0.0-",
        "1.0.0-01",
        "1.0.0-alpha..1",
        "1.0.0+",
        "1.0.0+bad_metadata",
    ],
)
def test_parse_version_rejects_invalid_semver(version: str) -> None:
    with pytest.raises(ValueError, match="not valid SemVer"):
        parse_version(version)
