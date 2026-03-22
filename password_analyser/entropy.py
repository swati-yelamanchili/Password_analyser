import math

def calculate_entropy(p):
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

    pool = 0

    if low:
        pool = pool + 26
    if up:
        pool = pool + 26
    if dig:
        pool = pool + 10
    if sym:
        pool = pool + 32

    if pool == 0:
        return 0

    entropy = len(p) * math.log2(pool)

    return entropy