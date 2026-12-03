#!/usr/bin/env python3
"""Runs every shipped Python example as its own program.

Each example under ``examples/python/`` is executed the way its docstring tells
a reader to run it, in a directory of its own.  Running the program rather than
importing ``build()`` is the point: the figure in the documentation comes from
``build()``, and the files a reader gets from
``python3 examples/python/<name>.py`` come from ``main()``.  An example that
only works through ``build()`` would pass the figure and fail the reader.

Every example must exit successfully.  An example that writes files must write
at least one non-empty file; the examples that only print a report or a
progress line are listed in ``NO_OUTPUT`` with the reason, so a new example
cannot quietly stop producing its output.
"""
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
EXAMPLES = os.path.join(REPO, "examples", "python")
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))

#: Examples that write no data by design, with the reason.
NO_OUTPUT = {
    "progress": "prints one line per solve event; writes no files",
    "quality_workflow": "writes temporary files only; prints its report",
    "trend_from_numpy": "prints the comparison; writes no files",
}

#: Files that belong to the build rather than to the example.
IGNORED_SUFFIXES = (".so", ".dylib", ".dll", ".pyd", ".ps")


def examples():
    """Every runnable example module, in a stable order."""
    return sorted(filename[:-3] for filename in os.listdir(EXAMPLES)
                  if filename.endswith(".py") and not filename.startswith("_"))


def run(module, directory):
    """Runs one example the way its docstring tells the reader to."""
    example = os.path.join(EXAMPLES, "%s.py" % module)
    environment = dict(os.environ)
    environment["SURFIT_BIN"] = BIN
    environment["PYTHONPATH"] = (
        BIN + os.pathsep + environment.get("PYTHONPATH", ""))
    result = subprocess.run([sys.executable, "-u", example], cwd=directory,
                            env=environment, capture_output=True)
    if result.returncode:
        raise AssertionError("python exited %d:\n%s\n%s" % (
            result.returncode,
            result.stdout.decode(errors="replace")[-2000:],
            result.stderr.decode(errors="replace")[-3000:]))


def produced_files(directory):
    """The files an example wrote, with build artefacts left out."""
    found = {}
    for root, _dirs, names in os.walk(directory):
        for name in names:
            path = os.path.join(root, name)
            if os.path.islink(path):
                continue
            if name.endswith(IGNORED_SUFFIXES) or name == "surfit.log":
                continue
            relative = os.path.relpath(path, directory)
            with open(path, "rb") as handle:
                found[relative] = handle.read()
    return found


def check(module):
    """Runs one example and checks the files it wrote."""
    with tempfile.TemporaryDirectory() as directory:
        run(module, directory)
        files = produced_files(directory)
        empty = sorted(name for name, content in files.items() if not content)
        if empty:
            raise AssertionError("empty output: %s" % ", ".join(empty))
        if not files and module not in NO_OUTPUT:
            raise AssertionError("no files produced")
        return len(files), sum(len(content) for content in files.values())


def main():
    found = examples()
    failures = []
    for module in sorted(set(NO_OUTPUT) - set(found)):
        failures.append("%s is listed in NO_OUTPUT but has no example"
                        % module)

    started = time.time()
    for module in found:
        try:
            files, size = check(module)
        except AssertionError as error:
            failures.append("%s: %s" % (module, error))
            print("FAIL %-18s %s" % (module, error))
        else:
            print("PASS %-18s %d file(s), %d bytes" % (module, files, size))
        sys.stdout.flush()

    print("\n%d example(s), %d failed, %.1f s"
          % (len(found), len(failures), time.time() - started))
    for failure in failures:
        print("  " + failure.replace("\n", "\n  "))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
