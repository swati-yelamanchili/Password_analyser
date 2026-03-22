import os
import random

from .patterns import get_blocklisted_core, is_blocklisted_password, is_year_or_date


def load_random_words():
    file_path = os.path.join(os.path.dirname(__file__), "data", "random-words.txt")
    words = []

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            word = line.strip().lower()
            if word != "":
                words.append(word)

    return words


SUGGESTION_WORDS = load_random_words()


def keep_alphanumeric(text):
    cleaned = ""

    i = 0
    while i < len(text):
        c = text[i]
        if ('a' <= c <= 'z') or ('A' <= c <= 'Z') or ('0' <= c <= '9'):
            cleaned = cleaned + c
        i = i + 1

    return cleaned


def suggest_password(p, issues):
    suggestions = []

    if "Too short" in issues:
        suggestions.append("Use a longer password or passphrase")

    if "Shorter than recommended" in issues:
        suggestions.append("Add more length before relying on complexity")

    if "Below the 15-character recommendation for standalone passwords" in issues:
        suggestions.append("Aim for 15 or more characters when you can")

    if "Repeated characters" in issues:
        suggestions.append("Avoid repeating the same character")

    if "Repeating pattern" in issues:
        suggestions.append("Avoid repeating the same chunk over and over")

    if "Contains an alphabetical or numeric sequence" in issues:
        suggestions.append("Avoid predictable sequences like 1234, 4321, abcd, or dcba")

    if "Contains a keyboard pattern" in issues:
        suggestions.append("Avoid keyboard walks like qwerty or 1234")

    if "Matches a common password or direct variation" in issues:
        suggestions.append("Replace common words with unrelated words that are harder to guess")

    if "Built from a common password plus easy numbers" in issues:
        suggestions.append("Appending a year or a few digits is not enough to strengthen a common password")

    if "Built from multiple dictionary words" in issues:
        suggestions.append("If you use a passphrase, add more unrelated words or choose less obvious ones")

    if "Contains a year or date" in issues:
        suggestions.append("Avoid years, birthdays, and date-style patterns")

    # General improvement
    if len(p) < 12:
        suggestions.append("Increase password length (at least 12–16 characters)")

    return suggestions


def improve_password(p, issues=None):
    new_pass = p.lower()

    # -------- replace common leet --------
    mapping = {
        '@': 'a',
        '0': 'o',
        '1': '',
        '3': 'e',
        '$': 's',
        '5': 's',
        '7': 't'
    }

    temp = ""
    i = 0
    while i < len(new_pass):
        c = new_pass[i]
        if c in mapping:
            temp = temp + mapping[c]
        else:
            temp = temp + c
        i = i + 1

    new_pass = temp
    new_pass = keep_alphanumeric(new_pass)

    # -------- remove numbers at end --------
    while len(new_pass) > 0 and new_pass[-1] >= '0' and new_pass[-1] <= '9':
        new_pass = new_pass[:-1]

    # -------- build passphrase --------
    replace_base = False

    if issues is None:
        issues = []

    if len(new_pass) < 6:
        replace_base = True

    if is_blocklisted_password(p):
        replace_base = True

    if get_blocklisted_core(p) != "":
        replace_base = True

    if is_year_or_date(p):
        replace_base = True

    if "Contains a keyboard pattern" in issues:
        replace_base = True

    if "Contains an alphabetical or numeric sequence" in issues:
        replace_base = True

    if "Contains a year or date" in issues:
        replace_base = True

    if "Matches a common password or direct variation" in issues:
        replace_base = True

    if "Built from a common password plus easy numbers" in issues:
        replace_base = True

    if "Built from multiple dictionary words" in issues:
        replace_base = True

    i = 0
    while i < len(issues):
        if issues[i].startswith("Contains personal or app-specific terms"):
            replace_base = True
        i = i + 1

    if replace_base:
        result = ""
    else:
        result = new_pass

    # add random words
    while len(result) < 12:
        result = result + random.choice(SUGGESTION_WORDS).capitalize()

    # add random number
    result = result + str(random.randint(10, 99))

    return result
