import argparse
import getpass
import sys

from .industry_compare import analyze_with_industry_model, compare_scores
from .strength import analyze_password
from .suggestions import improve_password


def append_section(lines, title):
    if len(lines) > 0:
        lines.append("")
    lines.append(title)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Password analyser")
    parser.add_argument("--username", default="", help="Optional username for context-aware checks")
    parser.add_argument("--email", default="", help="Optional email for context-aware checks")
    parser.add_argument(
        "--skip-breach-check",
        action="store_true",
        help="Skip the online breach lookup",
    )
    return parser.parse_args(argv)


def get_password_input(prompt="Enter password: "):
    if not (sys.stdin.isatty() and sys.stderr.isatty()):
        print(prompt, end="", flush=True)
        password = sys.stdin.readline().rstrip("\n")
        print()
        return password

    return getpass.getpass(prompt)


def get_breach_count(password, skip_breach_check=False):
    if skip_breach_check:
        return -1

    from .breach_check import check_breach

    return check_breach(password)


def run_analysis(password, username="", email="", skip_breach_check=False):
    breach_count = get_breach_count(password, skip_breach_check=skip_breach_check)
    analysis = analyze_password(
        password,
        username=username,
        email=email,
        breach_count=breach_count,
    )
    industry = analyze_with_industry_model(
        password,
        username=username,
        email=email,
    )

    suggested_password = ""
    if analysis["score"] < 4:
        suggested_password = improve_password(password, analysis["issues"])

    return {
        "analysis": analysis,
        "industry": industry,
        "breach_count": breach_count,
        "suggested_password": suggested_password,
    }


def format_report(result):
    analysis = result["analysis"]
    industry = result["industry"]
    breach_count = result["breach_count"]
    suggested_password = result["suggested_password"]
    lines = []

    append_section(lines, "=== Password Analysis ===")
    lines.append(f"Entropy: {analysis['entropy']:.2f} bits")

    append_section(lines, "Strength score:")
    lines.append(f"{analysis['score']}/4 ({analysis['label']})")

    append_section(lines, "Weaknesses:")
    if len(analysis["issues"]) > 0:
        i = 0
        while i < len(analysis["issues"]):
            lines.append(f"- {analysis['issues'][i]}")
            i = i + 1
    else:
        lines.append("- None detected")

    append_section(lines, "Estimated crack time:")
    lines.append(analysis["crack_estimate"])

    append_section(lines, "Industry comparison (zxcvbn):")
    if industry["available"]:
        lines.append(f"- Score: {industry['score']}/4 ({industry['label']})")
        lines.append(f"- Estimated crack time: {industry['crack_estimate']}")
        lines.append(f"- Warning: {industry['warning']}")

        if len(industry["patterns"]) > 0:
            lines.append("- Detected patterns: " + ", ".join(industry["patterns"]))

        if len(industry["suggestions"]) > 0:
            i = 0
            while i < len(industry["suggestions"]):
                lines.append(f"- Suggestion: {industry['suggestions'][i]}")
                i = i + 1

        lines.append("- Comparison: " + compare_scores(analysis["score"], industry["score"]))
    else:
        lines.append("- " + industry["message"])

    append_section(lines, "Breach status:")
    if breach_count > 0:
        lines.append(f"- Found in known data breaches {breach_count:,} times")
    elif breach_count == 0:
        lines.append("- Not found in known breaches")
    else:
        lines.append("- Unavailable right now (network or API issue)")

    append_section(lines, "Improvement tips:")
    i = 0
    while i < len(analysis["guidance"]):
        lines.append(f"- {analysis['guidance'][i]}")
        i = i + 1

    if suggested_password != "":
        append_section(lines, "Suggested stronger password:")
        lines.append(suggested_password)

    return "\n".join(lines)


def main(argv=None):
    args = parse_args(argv)
    password = get_password_input("Enter password: ")
    result = run_analysis(
        password,
        username=args.username,
        email=args.email,
        skip_breach_check=args.skip_breach_check,
    )
    print(format_report(result))


if __name__ == "__main__":
    main()
