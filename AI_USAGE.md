# AI Usage

## Tools used
Claude 

## What I did vs. what AI did
I chose the project and designed it: the four calculators (interest, loan, goal,
budget), the money tracker (add, list, summary, history), the commands and flags,
the JSON data format, the file layout, and the testing requirements.

Claude wrote the code (core.py, storage.py, cli.py, main.py), the test suite
(61 tests), README.md, AGENTS.md, the GitHub Actions workflow, and the staged
commits, based on my written prompt. I did not write the code myself.

## Where AI was wrong or needed checking
- Claude's first version of `cli.main()` let argument errors exit the program
  directly instead of returning exit code 1. One of its own tests caught this,
  and it was fixed before the tests were committed.
- Claude tested on Python 3.9.25 on Linux, not my Python 3.9.6 on Mac, so I
  re-ran everything on my own machine.

## Verified by me
- `python3 -m pytest -v` → result: ________  date: ________
- README example commands run and match the README → date: ________
- GitHub Actions passing on main → date: ________

## What I would do differently
- Improve at turning what's in my mind into prompts, so the AI's output
  matches my vision instead of needing rounds of corrections.