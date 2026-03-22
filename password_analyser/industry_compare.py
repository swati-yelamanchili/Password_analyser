import os
import sys

from .patterns import build_context_terms


SCORE_LABELS = [
    "Very weak",
    "Weak",
    "Fair",
    "Strong",
    "Very strong",
]


def unavailable_result(message):
    return {
        "available": False,
        "message": message,
    }


def load_zxcvbn():
    try:
        from zxcvbn import zxcvbn
        return zxcvbn
    except ImportError:
        pass

    package_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".local-packages")

    if package_dir not in sys.path:
        sys.path.insert(0, package_dir)

    try:
        from zxcvbn import zxcvbn
    except ImportError:
        return None

    return zxcvbn


def unique_list(items):
    result = []
    seen = set()

    i = 0
    while i < len(items):
        item = items[i]
        if item not in seen:
            seen.add(item)
            result.append(item)
        i = i + 1

    return result


def summarize_patterns(sequence):
    labels = []
    i = 0

    while i < len(sequence):
        pattern = sequence[i].get("pattern", "")

        if pattern == "dictionary":
            labels.append("dictionary word")
        elif pattern == "date":
            labels.append("date")
        elif pattern == "repeat":
            labels.append("repetition")
        elif pattern == "sequence":
            labels.append("sequence")
        elif pattern == "spatial":
            labels.append("keyboard pattern")
        elif pattern == "regex":
            labels.append("predictable structure")

        i = i + 1

    return unique_list(labels)


def analyze_with_industry_model(password, username="", email=""):
    zxcvbn = load_zxcvbn()

    if zxcvbn is None:
        return unavailable_result("zxcvbn is not installed in this project.")

    context_terms = build_context_terms(username=username, email=email)
    try:
        result = zxcvbn(password, user_inputs=context_terms)
    except Exception as exc:
        return unavailable_result("zxcvbn analysis failed: " + str(exc))

    feedback = result.get("feedback") or {}
    crack_times = result.get("crack_times_display") or {}
    sequence = result.get("sequence") or []
    score = result.get("score", 0)

    try:
        score = int(score)
    except (TypeError, ValueError):
        score = 0

    if score < 0:
        score = 0
    if score >= len(SCORE_LABELS):
        score = len(SCORE_LABELS) - 1

    warning = feedback.get("warning") or "No specific warning."
    suggestions = feedback.get("suggestions") or []
    crack_estimate = crack_times.get("offline_slow_hashing_1e4_per_second")

    if crack_estimate is None:
        crack_estimate = crack_times.get("offline_fast_hashing_1e10_per_second", "Unavailable")

    if not isinstance(suggestions, list):
        suggestions = [str(suggestions)]

    return {
        "available": True,
        "score": score,
        "label": SCORE_LABELS[score],
        "crack_estimate": crack_estimate,
        "warning": warning,
        "suggestions": suggestions,
        "patterns": summarize_patterns(sequence),
    }


def compare_scores(our_score, industry_score):
    diff = our_score - industry_score

    if diff == 0:
        return "Both models agree on the overall strength tier."

    if diff < 0:
        points = abs(diff)
        if points == 1:
            return "Your analyser is stricter by 1 point."
        return "Your analyser is stricter by " + str(points) + " points."

    if diff == 1:
        return "Your analyser is more lenient by 1 point."

    return "Your analyser is more lenient by " + str(diff) + " points."
