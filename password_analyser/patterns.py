import os


SEQUENCE_MIN_LENGTH = 4


def has_sequence_run(text):
    if len(text) < SEQUENCE_MIN_LENGTH:
        return False

    up_count = 1
    down_count = 1
    i = 0

    while i < len(text) - 1:
        diff = ord(text[i + 1]) - ord(text[i])

        if diff == 1:
            up_count = up_count + 1
            down_count = 1
        elif diff == -1:
            down_count = down_count + 1
            up_count = 1
        else:
            up_count = 1
            down_count = 1

        if up_count >= SEQUENCE_MIN_LENGTH or down_count >= SEQUENCE_MIN_LENGTH:
            return True

        i = i + 1

    return False


def is_sequence(p):
    current = ""
    current_kind = ""
    i = 0

    while i < len(p):
        c = p[i]
        lower_c = c.lower()

        if 'a' <= lower_c <= 'z':
            kind = "letter"
            normalized = lower_c
        elif '0' <= c <= '9':
            kind = "digit"
            normalized = c
        else:
            kind = ""
            normalized = ""

        if kind == "":
            if has_sequence_run(current):
                return True
            current = ""
            current_kind = ""
        elif kind == current_kind:
            current = current + normalized
        else:
            if has_sequence_run(current):
                return True
            current = normalized
            current_kind = kind

        i = i + 1

    return has_sequence_run(current)


def is_repeated(p):
    if len(p) < 3:
        return False

    i = 1
    while i < len(p):
        if p[i] != p[0]:
            return False
        i = i + 1
    return True


def is_pattern_repeat(p):
    l = len(p)

    i = 1
    while i <= l // 2:
        part = p[0:i]

        if len(part) >= 2 and part * (l // i) == p:
            return True

        i = i + 1

    return False


def load_words():
    words = set()
    file_path = os.path.join(os.path.dirname(__file__), "data", "wordlist.txt")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.strip().lower()
            if w != "":
                words.add(w)

    return words


words = load_words()


def keep_alphanumeric(text):
    cleaned = ""

    i = 0
    while i < len(text):
        c = text[i]
        if ('a' <= c <= 'z') or ('A' <= c <= 'Z') or ('0' <= c <= '9'):
            cleaned = cleaned + c
        i = i + 1

    return cleaned


def compact_alphanumeric(text):
    return keep_alphanumeric(text.lower())


def canonicalize_password(p):
    return keep_alphanumeric(normalize_leet(p).lower())


def trim_edge_digits(text):
    start = 0
    end = len(text)

    while start < end and text[start] >= '0' and text[start] <= '9':
        start = start + 1

    while end > start and text[end - 1] >= '0' and text[end - 1] <= '9':
        end = end - 1

    return text[start:end]


def is_blocklisted_password(p, extra_words=None):
    candidate = canonicalize_password(p)

    if candidate == "":
        return False

    if candidate in words:
        return True

    if extra_words is not None:
        i = 0
        while i < len(extra_words):
            term = canonicalize_password(extra_words[i])
            if term != "" and candidate == term:
                return True
            i = i + 1

    return False


def get_blocklisted_core(p, extra_words=None):
    candidate = canonicalize_password(p)
    core = trim_edge_digits(candidate)

    if core == "" or core == candidate:
        return ""

    if core in words:
        return core

    if extra_words is not None:
        i = 0
        while i < len(extra_words):
            term = canonicalize_password(extra_words[i])
            if term != "" and core == term:
                return core
            i = i + 1

    return ""


def contains_row_pattern(text, row):
    min_len = 4
    i = 0

    while i <= len(text) - min_len:
        j = i + min_len

        while j <= len(text):
            part = text[i:j]

            if part in row or part in row[::-1]:
                return True

            j = j + 1

        i = i + 1

    return False


def is_keyboard_pattern(p):
    text = compact_alphanumeric(p)
    rows = [
        "1234567890",
        "qwertyuiop",
        "asdfghjkl",
        "zxcvbnm",
    ]

    i = 0
    while i < len(rows):
        if contains_row_pattern(text, rows[i]):
            return True
        i = i + 1

    return False


def extract_digit_runs(p):
    runs = []
    current = ""
    i = 0

    while i < len(p):
        c = p[i]

        if c >= '0' and c <= '9':
            current = current + c
        else:
            if len(current) >= 4:
                runs.append(current)
            current = ""

        i = i + 1

    if len(current) >= 4:
        runs.append(current)

    return runs


def is_valid_month_day(month, day):
    return month >= 1 and month <= 12 and day >= 1 and day <= 31


def looks_like_date_digits(digits):
    if len(digits) == 4:
        year = int(digits)
        return year >= 1900 and year <= 2099

    if len(digits) == 8:
        year = int(digits[:4])
        month = int(digits[4:6])
        day = int(digits[6:8])
        if year >= 1900 and year <= 2099 and is_valid_month_day(month, day):
            return True

        day = int(digits[:2])
        month = int(digits[2:4])
        year = int(digits[4:8])
        if year >= 1900 and year <= 2099 and is_valid_month_day(month, day):
            return True

    if len(digits) == 6:
        year = int(digits[:2])
        month = int(digits[2:4])
        day = int(digits[4:6])
        if is_valid_month_day(month, day):
            return True

        day = int(digits[:2])
        month = int(digits[2:4])
        year = int(digits[4:6])
        if is_valid_month_day(month, day):
            return True

    return False


def is_year_or_date(p):
    runs = extract_digit_runs(p)

    i = 0
    while i < len(runs):
        if looks_like_date_digits(runs[i]):
            return True
        i = i + 1

    return False


def build_context_terms(username="", email="", app_name="Password_analyser"):
    values = [username, email, app_name]
    terms = []
    seen = set()
    generic = {"password", "email", "mail", "user", "name"}

    i = 0
    while i < len(values):
        value = values[i].lower()
        current = ""
        j = 0

        while j < len(value):
            c = value[j]

            if ('a' <= c <= 'z') or ('0' <= c <= '9'):
                current = current + c
            else:
                if len(current) >= 3 and current not in generic and current not in seen:
                    seen.add(current)
                    terms.append(current)
                current = ""

            j = j + 1

        if len(current) >= 3 and current not in generic and current not in seen:
            seen.add(current)
            terms.append(current)

        compact = canonicalize_password(value)
        if len(compact) >= 3 and compact not in generic and compact not in seen:
            seen.add(compact)
            terms.append(compact)

        i = i + 1

    return terms


def find_context_matches(p, context_terms):
    candidate = canonicalize_password(p)
    core = trim_edge_digits(candidate)
    matches = []
    seen = set()

    i = 0
    while i < len(context_terms):
        term = canonicalize_password(context_terms[i])

        if len(term) >= 3:
            if (term in candidate or term in core) and term not in seen:
                seen.add(term)
                matches.append(term)

        i = i + 1

    return matches


def has_dictionary_word(p):
    p = p.lower()
    norm = normalize_leet(p)

    i = 0
    while i < len(p):
        j = i + 3

        while j <= len(p):
            sub1 = p[i:j]
            sub2 = norm[i:j]

            if sub1 in words or sub2 in words:
                return True

            j = j + 1

        i = i + 1

    return False


def count_dictionary_words(p):
    p = p.lower()
    norm = normalize_leet(p)
    count = 0

    i = 0
    while i < len(p):
        j = i + 3

        while j <= len(p):
            sub = p[i:j]
            norm_sub = norm[i:j]

            if sub in words or norm_sub in words:
                count = count + 1
                i = j - 1   # skip ahead
                break

            j = j + 1

        i = i + 1

    return count


def normalize_leet(p):
    mapping = {
        '@': 'a',
        '0': 'o',
        '1': 'l',
        '3': 'e',
        '$': 's',
        '5': 's',
        '7': 't'
    }

    result = ""

    i = 0
    while i < len(p):
        c = p[i].lower()

        if c in mapping:
            result = result + mapping[c]
        else:
            result = result + c

        i = i + 1

    return result
