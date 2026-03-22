from .entropy import calculate_entropy
from .patterns import (
    build_context_terms,
    count_dictionary_words,
    find_context_matches,
    get_blocklisted_core,
    is_blocklisted_password,
    is_keyboard_pattern,
    is_pattern_repeat,
    is_repeated,
    is_sequence,
    is_year_or_date,
)


SCORE_LABELS = [
    "Very weak",
    "Weak",
    "Fair",
    "Strong",
    "Very strong",
]


CRACK_ESTIMATES = [
    "Instant",
    "Minutes to hours",
    "Hours to days",
    "Days to months",
    "Years or more",
]


def count_character_types(p):
    low = False
    up = False
    dig = False
    sym = False

    i = 0
    while i < len(p):
        c = p[i]

        if c >= 'a' and c <= 'z':
            low = True
        elif c >= 'A' and c <= 'Z':
            up = True
        elif c >= '0' and c <= '9':
            dig = True
        else:
            sym = True

        i = i + 1

    count = 0

    if low:
        count = count + 1
    if up:
        count = count + 1
    if dig:
        count = count + 1
    if sym:
        count = count + 1

    return count


def is_letters_only(p):
    if len(p) == 0:
        return False

    i = 0
    while i < len(p):
        c = p[i]
        if not (('a' <= c <= 'z') or ('A' <= c <= 'Z')):
            return False
        i = i + 1

    return True


def add_unique(items, value):
    if value not in items:
        items.append(value)


def base_score(password, entropy):
    length = len(password)
    char_types = count_character_types(password)

    if length < 8:
        score = 0
    elif length < 10:
        score = 1
    elif length < 12:
        score = 2
    elif length < 16:
        score = 3
    else:
        score = 4

    if length >= 10 and char_types >= 3 and score < 4:
        score = score + 1

    if entropy < 28:
        score = min(score, 0)
    elif entropy < 36:
        score = min(score, 1)
    elif entropy < 60:
        score = min(score, 2)

    if char_types == 1 and length < 12:
        score = min(score, 1)
    elif char_types == 2 and length < 10:
        score = min(score, 1)

    if score < 0:
        return 0
    if score > 4:
        return 4

    return score


def build_guidance(password, issues, score):
    guidance = []

    if "Too short" in issues:
        add_unique(guidance, "Use at least 12 characters; 15+ is better for standalone passwords.")

    if "Shorter than recommended" in issues:
        add_unique(guidance, "Add more length before relying on complexity.")

    if "Below the 15-character recommendation for standalone passwords" in issues:
        add_unique(guidance, "If this is a standalone password, consider pushing it to 15+ characters.")

    if "Matches a common password or direct variation" in issues:
        add_unique(guidance, "Avoid common passwords even when you swap letters for symbols.")

    if "Built from a common password plus easy numbers" in issues:
        add_unique(guidance, "Adding a year or a few digits to a common word is still easy to guess.")

    if "Built from multiple dictionary words" in issues:
        add_unique(guidance, "If you use a passphrase, prefer longer phrases with less obvious word combinations.")

    if "Contains a keyboard pattern" in issues:
        add_unique(guidance, "Avoid keyboard walks like qwerty or 1234.")

    if "Contains an alphabetical or numeric sequence" in issues:
        add_unique(guidance, "Avoid predictable runs like abcd, dcba, 1234, or 4321.")

    if "Contains a year or date" in issues:
        add_unique(guidance, "Avoid years, birthdays, and date-like patterns.")

    if "Repeated characters" in issues or "Repeating pattern" in issues:
        add_unique(guidance, "Avoid repeating the same character or chunk.")

    i = 0
    while i < len(issues):
        if issues[i].startswith("Contains personal or app-specific terms"):
            add_unique(guidance, "Avoid your name, email, or app-related words in the password.")
        i = i + 1

    if "Found in known data breaches" in issues:
        add_unique(guidance, "Do not reuse a password that appears in breach data.")

    if score >= 3 and len(guidance) == 0:
        add_unique(guidance, "This looks solid. Keep it unique for each account.")
    elif len(guidance) == 0:
        add_unique(guidance, "Use a longer, less predictable phrase with unrelated words.")

    return guidance


def analyze_password(password, username="", email="", breach_count=-1):
    entropy = calculate_entropy(password)
    score = base_score(password, entropy)
    issues = []

    context_terms = build_context_terms(username=username, email=email)
    context_matches = find_context_matches(password, context_terms)
    blocklisted_core = get_blocklisted_core(password, extra_words=context_terms)
    dictionary_word_count = count_dictionary_words(password)

    if len(password) < 8:
        add_unique(issues, "Too short")
        score = 0
    elif len(password) < 12:
        add_unique(issues, "Shorter than recommended")
    elif len(password) < 15:
        add_unique(issues, "Below the 15-character recommendation for standalone passwords")
        score = min(score, 3)

    if is_blocklisted_password(password, extra_words=context_terms):
        add_unique(issues, "Matches a common password or direct variation")
        score = 0
    elif blocklisted_core != "":
        add_unique(issues, "Built from a common password plus easy numbers")
        score = min(score, 1)
    elif is_letters_only(password) and len(password) < 24 and dictionary_word_count >= 4:
        add_unique(issues, "Built from multiple dictionary words")
        score = min(score, 3)

    if is_keyboard_pattern(password):
        add_unique(issues, "Contains a keyboard pattern")
        score = min(score, 1)

    if is_sequence(password):
        add_unique(issues, "Contains an alphabetical or numeric sequence")
        score = min(score, 1)

    if is_repeated(password):
        add_unique(issues, "Repeated characters")
        score = 0
    elif is_pattern_repeat(password):
        add_unique(issues, "Repeating pattern")
        score = min(score, 1)

    if is_year_or_date(password):
        add_unique(issues, "Contains a year or date")
        score = min(score, 1)

    if len(context_matches) > 0:
        preview = ", ".join(context_matches[:3])
        add_unique(issues, "Contains personal or app-specific terms: " + preview)
        score = min(score, 1)

    if breach_count > 0:
        issues.insert(0, "Found in known data breaches")
        score = 0

    guidance = build_guidance(password, issues, score)

    return {
        "entropy": entropy,
        "score": score,
        "label": SCORE_LABELS[score],
        "crack_estimate": CRACK_ESTIMATES[score],
        "issues": issues,
        "guidance": guidance,
        "context_terms": context_terms,
    }
