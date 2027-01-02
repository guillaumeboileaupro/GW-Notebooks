# SPDX-License-Identifier: GPL-3.0-only
"""Execute one notebook in a clean kernel, without network and within limits.

    python -m gw_notebooks.run NOTEBOOK NEW_DIRECTORY [--profile cpu-smoke] [--seed SEED]

Writes executed.ipynb, the files exported by the notebook and manifest.json.
Exits with status 1 if execution or a check fails, and 2 if it cannot start.
"""
import argparse
import errno
import json
import os
from pathlib import Path
import platform
import resource
import socket
import subprocess
import sys
import tempfile
import time

from . import environment, evidence

PROFILES = environment.ROOT/"environments/profiles.json"
MARKER = "GW_NOTEBOOKS_NAMESPACE"


def load_profile(name):
    profiles = json.loads(PROFILES.read_text(encoding="utf-8"))["profiles"]
    if name not in profiles:
        raise RuntimeError("unknown profile: "+name)
    if not profiles[name]["available"]:
        raise RuntimeError(f"profile {name} is not available: {profiles[name]['reason']}")
    return profiles[name]


def network_reachable():
    """True if a route to a public address exists. No packet is sent."""
    for family, address in ((socket.AF_INET, "192.0.2.1"), (socket.AF_INET6, "2001:db8::1")):
        try:
            with socket.socket(family, socket.SOCK_DGRAM) as probe:
                probe.connect((address, 9))
            return True
        except OSError as error:
            if error.errno not in (errno.ENETUNREACH, errno.EADDRNOTAVAIL, errno.EAFNOSUPPORT,
                                   errno.EHOSTUNREACH):
                raise
    return False


def isolate(arguments):
    """Continue in a network namespace without interfaces, or fail."""
    if not network_reachable():
        return
    if os.environ.get(MARKER):
        raise RuntimeError("the network is still reachable inside the namespace")
    command = ["unshare", "--map-root-user", "--net"]
    try:
        allowed = subprocess.run([*command, "true"], stderr=subprocess.DEVNULL).returncode == 0
    except FileNotFoundError:
        allowed = False
    if not allowed:
        raise RuntimeError("cannot create a network namespace; see docs/EXECUTION.md")
    os.environ[MARKER] = "1"
    os.execvp(command[0], [*command, sys.executable, "-m", "gw_notebooks.run", *arguments])


def _source_state():
    """Commit of this repository, and whether tracked or new files differ from it."""
    git = ["git", "-c", "safe.directory=*", "-C", str(environment.ROOT)]
    commit = subprocess.run([*git, "rev-parse", "HEAD"], stdout=subprocess.PIPE, text=True)
    status = subprocess.run([*git, "status", "--porcelain"], stdout=subprocess.PIPE, text=True)
    if commit.returncode or status.returncode:
        raise RuntimeError("the repository commit cannot be determined")
    return {"commit": commit.stdout.strip(), "modified": bool(status.stdout.strip())}


def execute(notebook, directory, profile_name, seed):
    import nbformat
    from nbclient import NotebookClient

    profile = load_profile(profile_name)
    build = environment.verify()
    notebook, directory = Path(notebook).resolve(), Path(directory).resolve()
    document = nbformat.read(notebook, as_version=4)
    nbformat.validate(document)
    for cell in document.cells:  # Stored outputs must not survive in a failed run.
        if cell.cell_type == "code":
            cell.outputs, cell.execution_count = [], None
    document.metadata.get("gw_notebooks", {}).pop("outputs", None)
    source = _source_state()
    directory.mkdir(parents=True)  # An existing directory is never modified.
    (directory/"figures").mkdir()

    threads = str(profile["threads"])
    os.environ.update({name: threads for name in (
        "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "RAYON_NUM_THREADS")})
    os.environ.update(GW_RUN_DIRECTORY=str(directory), GW_PROFILE=profile_name, GW_SEED=str(seed),
                      GW_UPSTREAM=str(environment.checkout_directory()),
                      PYTHONHASHSEED="0", PYTHONNOUSERSITE="1")
    limit = profile["address_space_bytes"]
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))  # Inherited by the kernel.

    start = time.monotonic()
    deadline = start+profile["wall_time_seconds"]
    client = NotebookClient(
        document, kernel_name="python3", resources={"metadata": {"path": str(directory)}},
        timeout_func=lambda cell: max(1, int(deadline-time.monotonic())), interrupt_on_timeout=False)
    error = None
    # Unix sockets: a fresh network namespace has no usable loopback interface.
    with tempfile.TemporaryDirectory(prefix="gwnb-") as sockets:
        # Ignore personal kernels, configuration and IPython startup files.
        os.environ.update(JUPYTER_PREFER_ENV_PATH="1", JUPYTER_NO_CONFIG="1",
                          IPYTHONDIR=sockets+"/ipython")
        manager = client.create_kernel_manager()
        manager.transport, manager.ip = "ipc", sockets+"/kernel"
        try:
            client.execute()
        except Exception as failure:  # Any failure must be recorded, then reported.
            error = f"{type(failure).__name__}: {failure}"
    elapsed = time.monotonic()-start
    nbformat.write(document, directory/"executed.ipynb")
    found = evidence.metrics_problems(directory) if error is None else []
    manifest = {
        "schema": evidence.RUN_SCHEMA,
        "status": "failed" if error or found else "completed",
        "error": error or "; ".join(found) or None,
        "notebook": notebook.relative_to(environment.ROOT).as_posix()
        if notebook.is_relative_to(environment.ROOT) else notebook.name,
        "notebook_sha256": environment.sha256(notebook),
        "source": source, "seed": seed, "profile": {"name": profile_name, **profile},
        "network": "reachable" if network_reachable() else "isolated",
        "environment": {"system": platform.platform(), "build": build,
                        "locked_packages": environment.locked_versions()},
        "resources": {
            "wall_time_seconds": round(elapsed, 3),
            "largest_process_peak_bytes":
                resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024},
        "files_sha256": evidence.digests(directory),
    }
    (directory/evidence.MANIFEST).write_text(
        json.dumps(manifest, indent=2, sort_keys=True)+"\n", encoding="ascii")
    return manifest


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notebook", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--profile", default="cpu-smoke")
    parser.add_argument("--seed", type=int, default=20270101)
    args = parser.parse_args(arguments)
    try:
        if args.seed < 0:
            raise RuntimeError("nonnegative seed required")
        load_profile(args.profile)
        isolate(arguments)
        manifest = execute(args.notebook, args.directory, args.profile, args.seed)
    except (RuntimeError, OSError) as error:
        print("cannot run:", error, file=sys.stderr)
        return 2
    found = evidence.problems(args.directory)
    print(json.dumps({k: manifest[k] for k in ("status", "error", "network", "resources")}, indent=2))
    print("\n".join(found) if found else "valid run")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
