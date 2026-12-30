# tasksmd-check

I did not find a tool that checks a TASKS.md file against the spec's own conformance rules.

## Run
Python 3.10+, no packages.

```
python tasksmd_check.py path/to/TASKS.md
python -m unittest
```

## Limits
Covers section 11 of the 1.0 draft. Secret detection is a few patterns, not a scanner. Passes all three example ledgers and the template in their repo.

Not affiliated with Taskade.
