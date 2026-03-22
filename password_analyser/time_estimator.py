import math


def crack_time(entropy):
    guesses_per_second = 1000000000
    
    log_time = entropy - math.log2(guesses_per_second)
    
    return 2 ** log_time


def format_time(seconds):
    if seconds < 1:
        return "Instant"

    minutes = seconds / 60
    hours = minutes / 60
    days = hours / 24
    years = days / 365

    if years >= 1000000000:
        return "More than a billion years"
    elif years >= 1000000:
        return str(round(years / 1000000, 2)) + " million years"
    elif years >= 1000:
        return str(round(years / 1000, 2)) + " thousand years"
    elif years >= 1:
        return str(round(years, 2)) + " years"
    elif days >= 1:
        return str(round(days, 2)) + " days"
    elif hours >= 1:
        return str(round(hours, 2)) + " hours"
    elif minutes >= 1:
        return str(round(minutes, 2)) + " minutes"
    else:
        return str(round(seconds, 2)) + " seconds"
