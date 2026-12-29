# Module to contain the regular expressions used in the main file

import re

from bible_books import bible_chapt_dict, bible_dict

# Stop at a dash before prose or a separator before another book, e.g.
# "John 3:36-4:1, 2 John 1:7". The 2 is not a verse in John 4.
numbered_books = "|".join(
    re.escape(book)
    for book in sorted(bible_dict.keys() | bible_chapt_dict.keys())
    if book[0].isdigit()
)
verse_tail = (
    r"(?:[\d:]|[-–—](?= *[-–—\d])|(?<= )to(?= +\d)"
    rf"|[ ,;](?! *(?:{numbered_books}) *(?:\d|chapter)))*"
    r"\b(?:rcu17[ts]s|[A-Za-z][A-Za-z\-]*)?"
)

# Regex for finding the "3:14" number portion of the bible verse
number_regex = re.compile(r"\d{1,3}:\d{1,3}" + verse_tail)

# Chapter and verse at each end of a range, including shorthand in lists
verse_range_regex = re.compile(
    r"(?:(\d{1,3}):)?(\d{1,3})(?: *[-–—] *(?:(\d{1,3}):)?(\d{1,3}))?"
)

# Regex for finding a verse with chapter ... verse ...
chapter_regex = re.compile(
    r"\bchapter \d{1,3} verses? \d{1,3}"
    r"(?:(?: *[-–—] *| +to +)chapter \d{1,3} verses? \d{1,3})?"
    + verse_tail
)

# Regex for finding the full chapter
full_chapter_num_regex = re.compile(r"\b(?!\d+\b|chapter|verse|to\b)(?:\w+?|gr?e?e?k esth?e?r?|addi?t?i?o?n?s? *(?:to)? *esth?e?r?|(?:lett?e?r?|ep) *(?:of)? *jere?m?i?a?h?) *\d[\d,; \-]*(?! :|:)\b ?(?:rcu17[ts]s|[A-Za-z\-]*)?")

# Regex for finding the full chapter with the word "chapter"
full_chapter_chapt_regex = re.compile(r"\b[1234]? ?(?:[A-Za-z]+?|gr?e?e?k esth?e?r?|addi?t?i?o?n?s? *(?:to)? *esth?e?r?|(?:lett?e?r?|ep) *(?:of)? *jere?m?i?a?h?) chapters? \d[\d,; \-]*\b(?! verse|verse) ?(?:rcu17[ts]s|[A-Za-z\-]*)?")

# Regex to find the bible version at the end of the string
bible_version_regex = re.compile(r" +(?:[A-Za-z\-]*|rcu17[ts]s)\Z")

# Regex to find the number portion of the bible verse
num_portion_regex = re.compile(r" *\d[\d,; \-]*(?:$|\Z)")
