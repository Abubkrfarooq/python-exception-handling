"""Hands-on tour of Python exception handling.

Run everything:        python python_exception_handling.py
See runnable sections: python python_exception_handling.py --list
Run one section:       python python_exception_handling.py --section 9
"""

import argparse
import contextlib
import functools
import json
import logging
import os
import sys
import tempfile
import time
import traceback

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("error_handling")


def heading(number, title):
    print(f"\n{'=' * 64}\n{number}. {title}\n{'=' * 64}")


# 1 ---------------------------------------------------------------------
def split_bill_demo():
    """The basic shape: risky code in try, recovery in except."""
    people = 0
    try:
        share = 2400 / people
        print(f"  Each person pays {share}")
    except ZeroDivisionError:
        print("  Nobody to split the bill with, so nothing to divide.")


# 2 ---------------------------------------------------------------------
def marks_percentage(raw):
    """Several except blocks, narrowest problem first."""
    try:
        obtained = int(raw)
        return obtained / 1100 * 100
    except ValueError:
        print(f"  {raw!r} is not a number")
    except TypeError:
        print(f"  {raw!r} is the wrong kind of value")
    return None


def multiple_handlers_demo():
    for raw in ["950", "nine", None]:
        print(f"  marks_percentage({raw!r}) -> {marks_percentage(raw)}")


# 3 ---------------------------------------------------------------------
def read_notes_demo():
    """else runs only on success; finally runs no matter what."""
    for path in ["notes-that-do-not-exist.txt", __file__]:
        handle = None
        try:
            handle = open(path, encoding="utf-8")
        except FileNotFoundError:
            print(f"  Missing file: {path}")
        else:
            print(f"  Read {len(handle.read())} characters from {os.path.basename(path)}")
        finally:
            if handle is not None:
                handle.close()
                print("  File closed in finally.")


# 4 ---------------------------------------------------------------------
def broad_catch_demo():
    """except Exception plus logging keeps the full story of a surprise."""
    try:
        raise RuntimeError("the printer caught fire (not really)")
    except Exception:
        logger.exception("Something unexpected happened")


# 5 ---------------------------------------------------------------------
def load_settings():
    try:
        with open("settings-that-do-not-exist.ini", encoding="utf-8"):
            pass
    except OSError:
        logger.warning("Settings could not be loaded here; caller decides next")
        raise  # bare raise keeps the original error and traceback


def reraise_demo():
    try:
        load_settings()
    except OSError as err:
        print(f"  Caller still sees the original problem: {type(err).__name__}")


# 6 ---------------------------------------------------------------------
class ServiceError(Exception):
    """Base class for errors this program raises on purpose."""

    status = 500

    def __init__(self, message):
        super().__init__(message)


class InvalidInput(ServiceError):
    status = 400


class MissingRecord(ServiceError):
    status = 404


STUDENTS = {101: "Ayesha", 102: "Bilal"}


def find_student(roll_number):
    if not isinstance(roll_number, int):
        raise InvalidInput(f"roll number must be a whole number, got {roll_number!r}")
    if roll_number not in STUDENTS:
        raise MissingRecord(f"no student with roll number {roll_number}")
    return STUDENTS[roll_number]


def custom_errors_demo():
    for roll in ["abc", 101, 999]:
        try:
            print(f"  Found {find_student(roll)}")
        except ServiceError as err:
            print(f"  [{err.status}] {err}")


# 7 ---------------------------------------------------------------------
PREFERENCES = {"theme": "dark"}


def preference(name):
    try:
        return PREFERENCES[name]
    except KeyError as err:
        raise ServiceError(f"preference {name!r} is not set") from err


def chaining_demo():
    try:
        preference("language")
    except ServiceError as err:
        print(f"  {err}")
        print(f"  Underlying cause: {err.__cause__!r}")


# 8 ---------------------------------------------------------------------
def error_details_demo():
    """Some exceptions carry useful fields, not just a message."""
    try:
        json.loads('{"name": }')
    except json.JSONDecodeError as err:
        print(f"  Problem: {err.msg}")
        print(f"  Where: line {err.lineno}, column {err.colno}")


# 9 ---------------------------------------------------------------------
def retry(attempts=3, first_wait=0.5, on=(Exception,)):
    """Decorator: try again after a growing pause when a call fails."""

    def decorate(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            wait = first_wait
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except on as err:
                    if attempt == attempts:
                        logger.error("%s gave up after %d tries", func.__name__, attempt)
                        raise
                    logger.warning(
                        "%s try %d failed (%s); waiting %.2fs",
                        func.__name__, attempt, err, wait,
                    )
                    time.sleep(wait)
                    wait *= 2

        return wrapper

    return decorate


_call_count = {"n": 0}


@retry(attempts=4, first_wait=0.1, on=(ConnectionError,))
def fetch_weather():
    _call_count["n"] += 1
    if _call_count["n"] < 3:
        raise ConnectionError("weather service unreachable")
    return "31C and sunny"


def retry_demo():
    _call_count["n"] = 0
    print(f"  Weather: {fetch_weather()} (after {_call_count['n']} tries)")


# 10 --------------------------------------------------------------------
@contextlib.contextmanager
def open_session(name):
    print(f"  session {name}: opened")
    try:
        yield name
    except Exception as err:
        print(f"  session {name}: rolling back because of {err!r}")
        raise
    finally:
        print(f"  session {name}: closed")


class IgnoreBadDivision:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is ZeroDivisionError:
            print("  bad division quietly ignored by __exit__")
            return True
        return False


def context_managers_demo():
    with open_session("checkout"):
        print("  taking payment...")
    try:
        with open_session("refund"):
            raise ValueError("card declined")
    except ValueError as err:
        print(f"  Caller handles: {err}")
    with IgnoreBadDivision():
        1 / 0
    print("  Program carries on.")


# 11 --------------------------------------------------------------------
def suppress_demo():
    """When a failure is expected and harmless, say so in one line."""
    with contextlib.suppress(FileNotFoundError):
        os.remove("leftover.tmp")
    print("  Cleanup done, whether or not the file was there.")


# 12 --------------------------------------------------------------------
def price_of(menu, item):
    try:
        return menu[item]
    except KeyError:
        return None


def price_of_checked(menu, item):
    if item in menu:
        return menu[item]
    return None


def style_demo():
    menu = {"chai": 80}
    print(f"  Try-first style:  chai={price_of(menu, 'chai')}, coffee={price_of(menu, 'coffee')}")
    print(f"  Check-first style: chai={price_of_checked(menu, 'chai')}, coffee={price_of_checked(menu, 'coffee')}")


# 13 --------------------------------------------------------------------
def error_group_demo():
    """Several failures at once, sorted by type with except* (3.11+)."""
    try:
        raise ExceptionGroup(
            "form had problems",
            [ValueError("email looks wrong"), TypeError("age must be a number"),
             ValueError("phone is too short")],
        )
    except* ValueError as group:
        print(f"  Value problems: {[str(e) for e in group.exceptions]}")
    except* TypeError as group:
        print(f"  Type problems: {[str(e) for e in group.exceptions]}")


# 14 --------------------------------------------------------------------
def add_note_demo():
    """Attach context to an error as it travels upward (3.11+)."""
    try:
        try:
            raise ConnectionError("payment service timed out")
        except ConnectionError as err:
            err.add_note("while charging invoice 1042")
            raise
    except ConnectionError as err:
        print(f"  {err} | notes: {err.__notes__}")


# 15 --------------------------------------------------------------------
def finally_and_generators_demo():
    def early_return():
        try:
            return "value from try"
        finally:
            print("  finally ran before the return finished")

    print(f"  got: {early_return()!r}")

    def countdown():
        try:
            yield 3
            yield 2
            yield 1
        finally:
            print("  generator cleaned up")

    numbers = countdown()
    print(f"  counted {next(numbers)}, {next(numbers)} then stopped early")
    numbers.close()


# 16 --------------------------------------------------------------------
def read_json_safely(path):
    """One handler per realistic way reading a JSON file can go wrong."""
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        logger.error("No such file: %s", path)
    except PermissionError:
        logger.error("Not allowed to read: %s", path)
    except json.JSONDecodeError as err:
        logger.error("Broken JSON in %s at line %d: %s", path, err.lineno, err.msg)
    except UnicodeDecodeError as err:
        logger.error("Text encoding problem in %s: %s", path, err)
    except OSError as err:
        logger.error("Could not read %s: %s", path, err)
    return None


def safe_json_demo():
    print(f"  Missing file result: {read_json_safely('no-such-data.json')}")
    with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write("{ not json")
    try:
        print(f"  Broken file result: {read_json_safely(tmp.name)}")
    finally:
        os.remove(tmp.name)


# 17 --------------------------------------------------------------------
def validate_age(raw):
    """Turn low-level conversion errors into one clear domain error."""
    try:
        age = int(raw)
    except (TypeError, ValueError) as err:
        raise InvalidInput(f"age must be a whole number, got {raw!r}") from err
    if age < 0 or age > 120:
        raise InvalidInput(f"age {age} does not look realistic")
    return age


def validation_demo():
    for raw in ["27", "twenty", "300"]:
        try:
            print(f"  Age accepted: {validate_age(raw)}")
        except InvalidInput as err:
            print(f"  Age refused: {err}")


# 18 --------------------------------------------------------------------
def traceback_and_assert_demo():
    try:
        {}["missing"]
    except KeyError:
        last = traceback.format_exc().strip().splitlines()[-1]
        print(f"  Traceback as text ends with: {last}")
    try:
        assert 2 + 2 == 5, "maths is broken"
    except AssertionError as err:
        print(f"  Assertion caught: {err} (asserts are for our own checks, not user input)")


# 19 --------------------------------------------------------------------
def batch_demo():
    """One bad row should not sink the whole batch."""
    readings = ["36.5", "sensor-off", "0", "37.1"]
    for reading in readings:
        try:
            value = 100 / float(reading)
        except (ValueError, ZeroDivisionError) as err:
            print(f"  Skipping {reading!r}: {err}")
            continue
        print(f"  {reading!r} -> {value:.2f}")


# 20 --------------------------------------------------------------------
def exit_stack_demo():
    """Register several cleanups; all of them run, even on failure."""
    with contextlib.ExitStack() as stack:
        stack.callback(print, "  cleanup: cache flushed")
        stack.callback(print, "  cleanup: connection returned")
        print("  doing the work...")
        raise RuntimeError("disk full")


def exit_stack_section():
    try:
        exit_stack_demo()
    except RuntimeError as err:
        print(f"  Caller sees: {err}")


SECTIONS = [
    (1, "Basic try/except", split_bill_demo),
    (2, "Multiple except blocks", multiple_handlers_demo),
    (3, "else and finally", read_notes_demo),
    (4, "Catching broadly and logging", broad_catch_demo),
    (5, "Re-raising after logging", reraise_demo),
    (6, "Custom exception classes", custom_errors_demo),
    (7, "Exception chaining", chaining_demo),
    (8, "Reading exception details", error_details_demo),
    (9, "Retry with growing pauses", retry_demo),
    (10, "Context managers", context_managers_demo),
    (11, "contextlib.suppress", suppress_demo),
    (12, "Try-first vs check-first", style_demo),
    (13, "Exception groups (3.11+)", error_group_demo),
    (14, "add_note (3.11+)", add_note_demo),
    (15, "finally, returns and generators", finally_and_generators_demo),
    (16, "Safe JSON file reading", safe_json_demo),
    (17, "Validation with domain errors", validation_demo),
    (18, "traceback text and assert", traceback_and_assert_demo),
    (19, "Skipping bad rows in a loop", batch_demo),
    (20, "ExitStack cleanup", exit_stack_section),
]


def main():
    parser = argparse.ArgumentParser(description="Python exception handling, section by section")
    parser.add_argument("--list", action="store_true", help="list the sections")
    parser.add_argument("--section", type=int, metavar="N", help="run only section N")
    args = parser.parse_args()

    if args.list:
        for number, title, _ in SECTIONS:
            print(f"{number:>2}. {title}")
        return
    chosen = SECTIONS
    if args.section is not None:
        chosen = [s for s in SECTIONS if s[0] == args.section]
        if not chosen:
            parser.error(f"there is no section {args.section}; try --list")
    for number, title, run in chosen:
        heading(number, title)
        run()


if __name__ == "__main__":
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer is needed for sections 13 and 14.")
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user.")
        sys.exit(130)
    except Exception:
        logger.exception("Unhandled error")
        sys.exit(1)
