#!/usr/bin/env python3
"""Check five pinned public Ufodia skills and a Codex reviewer. Use --apply to install."""

import argparse
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


# Last reviewed installations before the introduction of the reviewer.
BASELINE = {
    "formsemble": "0f08057d247178957fb8f4870686b4b911bf04f0",
    "intentweft": "e4bc60db65ef07eeaf94512d43ae6ceffed430e1",
    "venturemorph": "fc18aa53e5b600f7ef9b7ca68c7e77d87ca10ce6",
    "demandweft": "5694b0c722da72c0dcc150f41a12789918955fd3",
    "decision-recheck": "6a04c51cd186aecbf019ed4dba7fdf1c3b25e0c7",
}
AGENT = "ufodia-interaction-reviewer.toml"
MIB = 1024 * 1024


def pins(source):
    raw = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8-sig")
    pairs = json.loads(raw, object_pairs_hook=list)
    if (not raw.lstrip().startswith("{") or len(pairs) != len(BASELINE)
            or {name for name, _ in pairs} != BASELINE.keys()):
        raise ValueError("Supply each of the five Ufodia repository names exactly once")
    refs = dict(pairs)
    if any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{40}", v) for v in refs.values()):
        raise ValueError("Expected 40 lowercase hexadecimal characters per revision")
    return refs


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url, limit):
    with urllib.request.build_opener(NoRedirect).open(url, timeout=30) as response:
        data = response.read(limit + 1)
        if response.status != 200 or len(data) > limit:
            raise ValueError(f"Incomplete or oversized response from {url}")
        return data


def package(name, sha):
    """Read only the matching skill and optional profile into nested dictionaries."""
    data = fetch(f"https://codeload.github.com/ufodia/{name}/zip/{sha}", 8 * MIB)
    tree, agent, seen = {}, None, set()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        items = archive.infolist()
        if archive.comment != sha.encode() or len(items) > 512 or sum(i.file_size for i in items) > 16 * MIB:
            raise ValueError(f"Unexpected archive identity or size for {name}")
        for item in items:
            path = item.orig_filename.removesuffix("/")
            parts = path.split("/")
            kind = stat.S_IFMT(item.external_attr >> 16)
            if (parts[0] != f"{name}-{sha}" or len(parts) > 20 or path.lower() in seen
                    or kind not in (0, stat.S_IFDIR if item.is_dir() else stat.S_IFREG)
                    or any(not re.fullmatch(r"[a-zA-Z0-9_.-]+", p) or p.endswith(".")
                           or re.fullmatch(r"(?i:con|prn|aux|nul|com[0-9]|lpt[0-9])", p.split(".")[0])
                           for p in parts)):
                raise ValueError(f"Invalid archive member in {name}")
            seen.add(path.lower())
            if item.is_dir():
                continue
            if name == "formsemble" and parts[1:] == ["agents", AGENT]:
                agent = archive.read(item)
            elif parts[1:3] == ["skills", name] and len(parts) > 3:
                parent = tree
                for part in parts[3:-1]:
                    parent = parent.setdefault(part, {})
                    if not isinstance(parent, dict):
                        raise ValueError("Inconsistent archive paths")
                if parts[-1] in parent:
                    raise ValueError("Inconsistent archive paths")
                parent[parts[-1]] = archive.read(item)
    skill = tree.get("SKILL.md")
    if not isinstance(skill, bytes) or f"name: {name}".encode() not in skill.splitlines()[:5]:
        raise ValueError(f"Missing or mismatched skill for {name}")
    return tree, agent


def inspect(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if stat.S_ISLNK(info.st_mode) or reparse:
        raise ValueError(f"Refusing link or reparse point at {path}")
    return info


def check_parents(target):
    for path in (target.parents[2], target.parents[1], target.parent):
        info = inspect(path)
        if info is not None and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Expected directory at {path}")


def matches(path, expected):
    info = inspect(path)
    if info is None or expected is None:
        return info is expected
    if isinstance(expected, bytes):
        return (stat.S_ISREG(info.st_mode) and info.st_size == len(expected)
                and path.read_bytes() == expected)
    return (stat.S_ISDIR(info.st_mode) and {entry.name for entry in path.iterdir()} == expected.keys()
            and all(matches(path / name, value) for name, value in expected.items()))


def matches_main(name, sha, use_git):
    if use_git:
        url = f"https://github.com/ufodia/{name}.git"
        # Query a single public ref without cloning, updating a checkout or prompting.
        try:
            response = subprocess.run(
                ["git", "ls-remote", "--exit-code", "--refs", url, "refs/heads/main"],
                env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}, stdin=subprocess.DEVNULL,
                capture_output=True, timeout=45, check=True,
            )
        except subprocess.SubprocessError as exc:
            raise ValueError(f"Git could not verify ufodia/{name} main") from exc
        return response.stdout.splitlines() == [f"{sha}\trefs/heads/main".encode()]
    main = json.loads(fetch(f"https://api.github.com/repos/ufodia/{name}/git/ref/heads/main", 65536))
    return main.get("ref") == "refs/heads/main" and main.get("object", {}).get("sha") == sha


def plan(home, name, sha, previous, use_git=False):
    if not matches_main(name, sha, use_git):
        raise ValueError(f"Pin differs from ufodia/{name} main. Review main before updating the pins")
    skill, agent = package(name, sha)
    targets = [(home / ".agents" / "skills" / name, skill)]
    if name == "formsemble":
        if not agent or f'name = "{Path(AGENT).stem}"'.encode() not in agent.splitlines():
            raise ValueError(f"Missing or mismatched agents/{AGENT}")
        targets.append((home / ".codex" / "agents" / AGENT, agent))
    old = None
    changes = []
    for index, (path, desired) in enumerate(targets):
        check_parents(path)
        if matches(path, desired):
            continue
        prior = None
        if inspect(path) is not None:
            if previous != sha and old is None:
                old = package(name, previous)
            if not old or not matches(path, old[index]):
                raise ValueError(f"Preserving unrecognized local contents at {path}")
            prior = old[index]
        changes.append((path, prior, desired))
    return changes


def stage(path, tree):
    if isinstance(tree, bytes):
        with path.open("xb") as stream:
            stream.write(tree)
    else:
        path.mkdir()
        for name, value in tree.items():
            stage(path / name, value)


def install(home, changes):
    transaction = Path(tempfile.mkdtemp(dir=home, prefix=".ufodia-install-"))
    print(f"Staging and previous versions at {transaction}")
    moved = []
    try:
        for target, prior, desired in changes:
            staged = transaction / ("new-" + target.name)
            stage(staged, desired)
            if not matches(staged, desired):
                raise ValueError(f"Staging verification failed for {target}")
        for target, prior, desired in changes:
            check_parents(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not matches(target, prior):
                raise ValueError(f"Contents changed during installation at {target}")
            backup = transaction / ("old-" + target.name)
            if prior is not None:
                target.rename(backup)
            moved.append((target, prior, desired, backup))
            if not matches(backup, prior) or inspect(target) is not None:
                raise ValueError(f"Concurrent change at {target}")
            staged = transaction / ("new-" + target.name)
            if isinstance(desired, bytes):
                # Unlike POSIX rename, link fails if another file just appeared.
                os.link(staged, target)
                staged.unlink()
            else:
                staged.rename(target)
            if not matches(target, desired):
                raise ValueError(f"Installation verification failed for {target}")
    except BaseException:
        for target, prior, desired, backup in reversed(moved):
            try:
                check_parents(target)
                if matches(target, desired):
                    target.rename(transaction / ("failed-" + target.name))
                if prior is not None and inspect(target) is None and matches(backup, prior):
                    backup.rename(target)
                if not matches(target, prior):
                    raise ValueError("Concurrent edit preserved")
            except (OSError, ValueError) as error:
                print(f"Check {target} and {transaction} manually. {error}", file=sys.stderr)
        raise
    if not any(transaction.iterdir()):
        transaction.rmdir()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refs", required=True, help="JSON file of reviewed main revisions, or - for stdin")
    parser.add_argument("--previous", help="JSON pins of the previously installed release")
    parser.add_argument("--git", action="store_true", help="check public main revisions with git ls-remote")
    parser.add_argument("--apply", action="store_true", help="install after all checks pass")
    args = parser.parse_args(argv)
    home = Path.home()
    try:
        refs = pins(args.refs)
        previous = pins(args.previous) if args.previous else BASELINE
        with ThreadPoolExecutor(max_workers=5) as pool:
            plans = pool.map(lambda name: plan(home, name, refs[name], previous[name], args.git), BASELINE)
            changes = [item for batch in plans for item in batch]
        for name, sha in refs.items():
            print(f"Verified ufodia/{name} main {sha}")
        for target, prior, _ in changes:
            print("Update" if prior is not None else "Add", target)
        if changes and args.apply:
            install(home, changes)
        print("Dry run, no writes" if changes and not args.apply else "Verified 5 skills and 1 reviewer")
        return 0
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"Install stopped. {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
