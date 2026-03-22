# Password Analyser

A Python CLI project that evaluates password strength with a custom heuristic engine, compares the result against `zxcvbn`, optionally checks breach exposure through the Pwned Passwords API, and suggests stronger replacements.

This repository is designed to be both a usable command-line tool and a portfolio project that demonstrates Python packaging, rule-based analysis, API integration, graceful fallbacks, and automated testing.

## Overview

The analyser scores a password from `0` to `4`, explains why it received that score, and shows how the custom result compares with an industry-standard baseline.

It looks for signals such as:

- short length
- low character variety
- common-password matches and leetspeak variants
- keyboard patterns and numeric/alphabetic sequences
- repeated characters and repeated chunks
- years and date-like values
- personal context like username or email terms
- dictionary-heavy all-letter passphrases

## Highlights

- Custom password scoring engine with human-readable feedback
- Side-by-side comparison with `zxcvbn`
- Optional Have I Been Pwned range-query support
- Context-aware analysis using username and email
- Stronger-password suggestion generator
- Package-based project layout with reusable modules
- Automated tests covering scoring logic, CLI behavior, and dependency fallbacks

## Demo

Run the app:

```bash
python main.py
```

Or run it as a package:

```bash
python -m password_analyser
```

Example output:

```text
=== Password Analysis ===
Entropy: 72.10 bits

Strength score:
3/4 (Strong)

Weaknesses:
- Shorter than recommended

Estimated crack time:
Days to months

Industry comparison (zxcvbn):
- Score: 4/4 (Very strong)
- Estimated crack time: 4 months
- Warning: No specific warning.
- Comparison: Your analyser is stricter by 1 point.

Breach status:
- Unavailable right now (network or API issue)

Improvement tips:
- Add more length before relying on complexity.
```

## Features

- Scores passwords from `Very weak` to `Very strong`
- Produces issue-specific feedback instead of only a raw score
- Normalizes common leetspeak substitutions like `p@ssw0rd`
- Detects predictable structures like `qwerty`, `1234`, repeated characters, and repeated patterns
- Flags date-like patterns and personal-context matches
- Compares custom scoring against `zxcvbn`
- Suggests stronger passwords when the input is not top-tier
- Falls back cleanly when optional dependencies or network access are unavailable

## Project Structure

```text
Password_analyser/
├── main.py
├── README.md
├── requirements.txt
├── password_analyser/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── breach_check.py
│   ├── entropy.py
│   ├── industry_compare.py
│   ├── patterns.py
│   ├── strength.py
│   ├── suggestions.py
│   ├── time_estimator.py
│   └── data/
│       ├── random-words.txt
│       └── wordlist.txt
└── tests/
    ├── test_breach_check.py
    ├── test_industry_compare.py
    ├── test_main.py
    ├── test_patterns.py
    ├── test_strength.py
    └── test_suggestions.py
```

## How It Works

### 1. Custom Scoring

The custom analyser combines several heuristics:

1. password length
2. character class variety
3. entropy estimate
4. blocklist and common-password matching
5. common-word plus easy-number detection
6. keyboard-pattern detection
7. sequence detection
8. repeated-character and repeated-pattern checks
9. year/date detection
10. personal-context matching
11. dictionary-heavy phrase heuristics

### 2. Industry Comparison

The tool also runs the same password through `zxcvbn` and shows:

- the `zxcvbn` score
- the estimated crack-time string
- warnings and suggestions from the library
- a plain-English comparison between the two scoring systems

### 3. Breach Check

If enabled, the analyser queries the Pwned Passwords range API using the first 5 characters of the SHA-1 hash, which means the raw password is never sent over the network.

## Getting Started

### Prerequisites

- Python 3.10+

### Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run normally:

```bash
python main.py
```

Run as a package:

```bash
python -m password_analyser
```

Provide personal context:

```bash
python main.py --username swati --email swati@example.com
```

Skip the breach API request:

```bash
python main.py --skip-breach-check
```

## Testing

Run the test suite:

```bash
python -m unittest
```

The tests cover:

- core pattern detection
- score calculation
- dictionary-phrase handling
- `zxcvbn` fallback behavior
- breach-check fallback behavior
- stronger-password suggestions
- CLI execution from different working directories

## Security Notes

- Password input is hidden in interactive terminals.
- In non-interactive environments such as piped input, the tool falls back to standard input so it remains scriptable.
- The breach check uses the k-anonymity Pwned Passwords range API.
- Entropy-based strength estimates are heuristic only and should not be treated as a full substitute for real-world password auditing.

## Limitations

- The custom scoring model is intentionally simpler than `zxcvbn`.
- Dictionary-based heuristics are broad and may still need tuning.
- Suggestion generation is intentionally lightweight and not cryptographically strong.
- Live breach checks depend on network access and the availability of the external API.

## Future Improvements

- Add `pyproject.toml` for modern packaging
- Export reports as JSON
- Add batch analysis for password lists
- Provide colored terminal output
- Add CI for automated test runs on GitHub
- Build a small web UI with Flask or FastAPI

## Why This Is A Good Portfolio Project

This project demonstrates:

- modular Python project structure
- CLI design and user-oriented output formatting
- pattern-based text analysis
- external API integration with privacy-conscious querying
- resilient error handling for optional dependencies
- automated testing across both business logic and CLI behavior

## License

MIT License

