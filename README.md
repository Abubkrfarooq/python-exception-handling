# Python Exception Handling

Learn how to handle errors in Python — step by step, with simple examples.

One file. 20 small sections. Every section runs on its own.

---

## Quick Start

You need **Python 3.11 or newer**. Nothing else to install.

```bash
# Run all 20 sections
python python_exception_handling.py

# See the list of sections
python python_exception_handling.py --list

# Run only one section (example: section 9)
python python_exception_handling.py --section 9

# Run the tests
python -m unittest -v
```

## What You Will Learn

### The Basics (Sections 1–5)

| # | Topic | In simple words |
|---|-------|-----------------|
| 1 | Basic `try` / `except` | Catch an error so the program does not crash |
| 2 | Multiple `except` blocks | Handle different errors in different ways |
| 3 | `else` and `finally` | Code that runs on success, and code that always runs |
| 4 | Catching broadly | Catch any error and save its full detail in a log |
| 5 | Re-raising | Note the error here, let the caller decide what to do |

### Real-World Use (Sections 6–12)

| # | Topic | In simple words |
|---|-------|-----------------|
| 6 | Custom exceptions | Make your own error types with clear meanings |
| 7 | Exception chaining | Keep the original cause attached to the new error |
| 8 | Error details | Read extra info from an error, like line number |
| 9 | Retry | Try again after a short wait when a call fails |
| 10 | Context managers | Clean up automatically with the `with` block |
| 11 | `contextlib.suppress` | Ignore a small, expected error in one line |
| 12 | Try-first vs check-first | Two ways to look up a value safely |

### Advanced (Sections 13–20)

| # | Topic | In simple words |
|---|-------|-----------------|
| 13 | Exception groups | Handle many errors at the same time |
| 14 | `add_note` | Attach extra context to an error |
| 15 | `finally` and generators | Cleanup order when returning or closing |
| 16 | Safe JSON reading | One handler for each way a file can fail |
| 17 | Validation | Turn bad input into one clear error message |
| 18 | Traceback and `assert` | Error report as text, and internal checks |
| 19 | Bad rows in a loop | Skip one bad record, keep the rest running |
| 20 | `ExitStack` cleanup | Many cleanups, all of them guaranteed to run |

## Files

| File | Purpose |
|------|---------|
| `python_exception_handling.py` | All 20 examples |
| `test_python_exception_handling.py` | Tests for the helper functions |

## Good to Know

- Sections 13 and 14 need Python 3.11+ (`except*` and `add_note`).
- Sections 4 and 16 print log lines like `ERROR | message`. That is normal.
- The retry example waits a little between tries. That is also normal.
- Pressing Ctrl+C stops the program cleanly.
- Use `assert` only to check your own code — never to check user input.
