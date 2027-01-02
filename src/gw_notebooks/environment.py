# SPDX-License-Identifier: GPL-3.0-only
"""Build and verify the pinned environment.

    python -m gw_notebooks.environment build
    python -m gw_notebooks.environment verify

`build` is the only command that uses the network. Run it from a checkout, in
a virtual environment that already holds environments/requirements.lock.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT/"environments/requirements.lock"
UPSTREAM = ROOT/"environments/upstream.json"
SCHEMA = "gw-notebooks/build/1"
TOOLS = {"rustc": ["rustc", "--version"], "cargo": ["cargo", "--version"],
         "cmake": ["cmake", "--version"], "c++": ["c++", "--version"]}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checkout_directory():
    """Where the pinned repositories are built; GW_UPSTREAM overrides it."""
    return Path(os.environ.get("GW_UPSTREAM", ROOT/".upstream")).resolve()


def load_upstream(path=UPSTREAM):
    upstream = json.loads(Path(path).read_text(encoding="utf-8"))
    for name, item in upstream["repositories"].items():
        if not re.fullmatch("[0-9a-f]{40}", item["commit"]):
            raise ValueError(name+": a full commit SHA is required")
    return upstream


def locked_versions(path=LOCK):
    return dict(re.findall(r"^([A-Za-z0-9._-]+)==([^\s;\\]+)", Path(path).read_text(), re.M))


def _git(directory, *arguments):
    return subprocess.run(["git", "-C", str(directory), *arguments], check=True,
                          stdout=subprocess.PIPE, text=True).stdout.strip()


def build(directory=None):
    """Fetch each repository at its pinned commit, build it and record the products."""
    upstream = load_upstream()
    directory = Path(directory or checkout_directory())
    directory.mkdir(parents=True, exist_ok=True)
    record = {"schema": SCHEMA, "lock_sha256": sha256(LOCK), "upstream_sha256": sha256(UPSTREAM),
              "python": platform.python_version(), "machine": platform.machine(),
              "tools": {name: subprocess.run(command, check=True, stdout=subprocess.PIPE,
                                             text=True).stdout.splitlines()[0]
                        for name, command in TOOLS.items()},
              "repositories": {}}
    for name, item in upstream["repositories"].items():
        target = directory/name
        if not target.exists():
            subprocess.run(["git", "init", "-q", str(target)], check=True)
            _git(target, "remote", "add", "origin", f"{upstream['owner']}/{name}.git")
        _git(target, "fetch", "-q", "--depth", "1", "origin", item["commit"])
        _git(target, "checkout", "-q", "--detach", item["commit"])
        for command in item["build"]:
            command = [word.replace("{python}", sys.executable).replace("{root}", str(ROOT))
                       for word in command]
            print("+", name+":", *command, flush=True)
            subprocess.run(command, cwd=target, check=True)
        record["repositories"][name] = {
            "commit": item["commit"],
            "products_sha256": {p: sha256(target/p) for p in item["products"]}}
    record["packages"] = {name: version(name) for item in upstream["repositories"].values()
                          for name in item["distributions"]}
    (directory/"build.json").write_text(json.dumps(record, indent=2, sort_keys=True)+"\n")
    return record


def verify(directory=None):
    """Return the build record, or raise if the environment differs from the pins."""
    directory = Path(directory or checkout_directory())
    try:
        record = json.loads((directory/"build.json").read_text())
    except FileNotFoundError as error:
        raise RuntimeError("no build record: run `python -m gw_notebooks.environment build`") from error
    problems = []
    if record["lock_sha256"] != sha256(LOCK) or record["upstream_sha256"] != sha256(UPSTREAM):
        problems.append("the pins changed after the build")
    for name, expected in {**locked_versions(), **record["packages"]}.items():
        try:
            found = version(name)
        except PackageNotFoundError:
            found = None
        if found != expected:
            problems.append(f"{name}: expected {expected}, found {found}")
    for name, item in load_upstream()["repositories"].items():
        target = directory/name
        if not target.is_dir():
            problems.append(name+": checkout missing")
            continue
        if _git(target, "rev-parse", "HEAD") != item["commit"]:
            problems.append(name+": wrong commit")
        if _git(target, "status", "--porcelain", "--untracked-files=no"):
            problems.append(name+": modified source files")
        products = record["repositories"].get(name, {}).get("products_sha256", {})
        for product in item["products"]:
            path = target/product
            if not path.is_file() or sha256(path) != products.get(product):
                problems.append(f"{name}: {product} differs from the build record")
    if problems:
        raise RuntimeError("environment does not match the pins: "+"; ".join(problems))
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("build", "verify"))
    record = build() if parser.parse_args(argv).action == "build" else verify()
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
