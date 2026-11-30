# Login Log Analyzer

A small, beginner-friendly Python tool that reads a login log file, counts failed and successful login attempts, and flags IP addresses with **5 or more failed attempts**.

> This is a learning project. It uses **synthetic (made-up) data only**, runs entirely on your own computer, and never connects to the internet.

## What it does

1. Reads a text log file line by line.
2. Splits each line into its parts: date, time, result, user, IP.
3. Counts total failed and successful logins.
4. Counts failed attempts **per IP address**.
5. Flags any IP whose failures reach the threshold (default: 5).
6. Skips lines it can't understand and reports how many it skipped.
7. Prints a short report.

## Project structure

```
log-analyzer/
├── analyzer.py              # the program
├── README.md                # this file
├── sample_logs/
│   └── login_events.log     # main synthetic sample log
└── test_logs/               # small files for manual testing
    ├── test_empty.log
    ├── test_threshold.log
    └── test_messy.log
```

## Requirements

- Python 3.8 or newer
- No extra libraries: only Python's standard library is used

## How to run

Open a terminal in the `log-analyzer` folder.

Analyze the default sample log:

```
python analyzer.py
```

Analyze a different log file:

```
python analyzer.py test_logs/test_threshold.log
```

On Windows, use `py` instead of `python` if `python` doesn't work.

## Log format

Each line must look like this, with 5 parts separated by spaces:

```
2026-11-30 08:02:15 FAILED user=bob ip=203.0.113.5
```

| Part | Example | Notes |
|---|---|---|
| Date | `2026-11-30` | |
| Time | `08:02:15` | |
| Result | `FAILED` or `SUCCESS` | Upper/lower case doesn't matter |
| User | `user=bob` | Must start with `user=` |
| IP | `ip=203.0.113.5` | Must start with `ip=` |

Blank lines are ignored. Any other line that doesn't match this format is **skipped** and counted under "Skipped lines".

**About the sample data:** all IP addresses come from the ranges `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24`. These are reserved for documentation (RFC 5737) and never belong to real machines. All usernames are made up.

## Example output

```
========================================
LOGIN LOG REPORT
========================================
Total lines:       22
Failed logins:     17
Successful logins: 5
Skipped lines:     0

Failed attempts per IP:
  203.0.113.5: 4
  192.0.2.10: 7   <-- FLAGGED
  198.51.100.7: 1
  198.51.100.23: 5   <-- FLAGGED

Flagged IPs (5 or more failures): 2
  - 192.0.2.10
  - 198.51.100.23
```

## How it works

- `read_lines(path)` opens the file, removes extra spaces from each line, and drops blank lines.
- `parse_line(line)` splits a line with `.split()`, checks that it has the right format, and returns a dictionary such as `{"result": "FAILED", "ip": "203.0.113.5", ...}`. It returns `None` for lines it can't understand.
- `main()` loops over all lines, counts results, and keeps a dictionary `failed_by_ip` (IP → number of failures). It then flags IPs where `count >= THRESHOLD` and prints the report.
- If the log file doesn't exist, the program prints a friendly error instead of crashing.

To change the rule, edit `THRESHOLD = 5` at the top of `analyzer.py`.

## Manual testing

| Test | Command | Expected result |
|---|---|---|
| Main sample | `python analyzer.py` | 22 total, 17 failed, 5 success, 0 skipped; flags `192.0.2.10` and `198.51.100.23` |
| Empty file | `python analyzer.py test_logs/test_empty.log` | All zeros, flagged: None, no crash |
| Threshold boundary | `python analyzer.py test_logs/test_threshold.log` | 9 total, 9 failed; flags only `203.0.113.50` (exactly 5); `203.0.113.51` (4) is not flagged |
| Messy input | `python analyzer.py test_logs/test_messy.log` | 5 total, 2 failed, 1 success, 2 skipped, flagged: None |
| Missing file | `python analyzer.py test_logs/does_not_exist.log` | Friendly "could not find the log file" message, no crash |
| Threshold change | Set `THRESHOLD = 4`, run `python analyzer.py` | `203.0.113.5` is now flagged too |

## Limits: what this tool cannot determine

A flagged IP is a **reason to look closer, not proof of an attack**. This tool cannot tell you:

- **Intent.** It can't tell an attacker from someone who forgot their password, or from an app or script that keeps retrying with an old password.
- **Whether an attack succeeded.** It counts failures but doesn't check whether a success came *after* many failures (for example, 6 failures and then a success could mean a password was guessed).
- **Timing.** It counts over the whole file. 5 failures in 10 seconds and 5 failures over 3 hours are treated the same, so there's no time window.
- **Distributed attacks.** An attacker using many IPs with only a few failures each (for example, password spraying) won't reach the threshold and won't be flagged.
- **Who is behind an IP.** One IP can be shared by many people (office network, VPN, mobile carrier), and one attacker can switch between many IPs.
- **Whether the log is genuine or complete.** It trusts the file. It can't detect edited, deleted or fake log lines.
- **Other log formats.** Lines in a different format are skipped, not analyzed. **Always check the "Skipped lines" count:** a high number means the tool may be missing events.
- **Real-time activity.** It only reads a saved file after the fact. It doesn't monitor live logins or block anything.

**Threshold trade-off:** a low threshold catches more attacks but creates more false alarms (false positives). A high threshold creates fewer false alarms but misses more attacks (false negatives).

## Ideas for future improvements

- Count failures inside a time window (for example, 5 failures within 10 minutes)
- Flag "many failures followed by a success" for the same IP or user
- Count failures per username, to spot attacks on one account from many IPs
- Sort the report by number of failures
- Validate that IP addresses are correctly formatted (Python's `ipaddress` module)
- Save the report to a file