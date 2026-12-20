"""List the public functions whose docstring misses a required section.

Run from the project folder: python docs/check_docstrings.py
"""

import importlib
import inspect
import pkgutil
import sys

import automata_extensions

SECTIONS = ("Parameters", "Returns", "Complexity", "References")


def modules():
    """Yield every module of the package."""
    yield automata_extensions
    for info in pkgutil.walk_packages(
        automata_extensions.__path__, "automata_extensions."
    ):
        yield importlib.import_module(info.name)


def functions(module):
    """Yield (qualified name, object) for the public functions of a module."""
    for name, value in vars(module).items():
        if name.startswith("_"):
            continue
        if inspect.isfunction(value) and value.__module__ == module.__name__:
            yield "%s.%s" % (module.__name__, name), value
        elif inspect.isclass(value) and value.__module__ == module.__name__:
            for member_name, member in vars(value).items():
                if member_name.startswith("_"):
                    continue
                if isinstance(member, (classmethod, staticmethod)):
                    member = member.__func__
                elif isinstance(member, property):
                    member = member.fget
                if inspect.isfunction(member):
                    yield (
                        "%s.%s.%s" % (module.__name__, name, member_name),
                        getattr(value, member_name),
                    )


def main():
    """Print the problems and return 1 if there is any."""
    problems = []
    checked = 0
    for module in modules():
        for qualified, obj in functions(module):
            checked += 1
            doc = inspect.getdoc(obj) or ""
            missing = [item for item in SECTIONS if item not in doc]
            if missing:
                problems.append(
                    "%s: missing %s" % (qualified, ", ".join(missing))
                )
    for line in sorted(problems):
        print(line)
    print(
        "%d functions checked, %d with a missing section"
        % (checked, len(problems))
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
