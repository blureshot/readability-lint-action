"""Measure Flesch Reading Ease, Flesch-Kincaid Grade and sentence length in English prose."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path


def syllables(word):
    groups = re.findall("[aeiouy]+", word.lower())
    return max(
        1,
        len(groups)
        - int(
            word.lower().endswith("e") and not re.search("[^aeiouy]le$", word.lower())
        ),
    )


def check(path):
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"(?ms)^```.*?^```[^\n]*", "", text)
    text = re.sub(r"(?m)^#+ .*|^~~~.*|`[^`]*`", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    sentences = [
        re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", s)
        for s in re.split(r"[.!?]+|\n\s*\n", text)
    ]
    sentences = list(filter(bool, sentences))
    if not sentences:
        raise ValueError()
    words = sum(map(len, sentences))
    length = words / len(sentences)
    density = sum(syllables(w) for s in sentences for w in s) / words
    ease = 206.835 - 1.015 * length - 84.6 * density
    grade = 0.39 * length + 11.8 * density - 15.59
    print(
        f"Flesch Reading Ease {ease:.2f}, Flesch-Kincaid Grade {grade:.2f}, mean words {length:.2f}"
    )
    if not ease >= float(args.min_ease):
        yield "Reading ease below minimum"
    if not grade <= float(args.max_grade):
        yield "Grade exceeds maximum"
    for n, s in enumerate(sentences, 1):
        if len(s) > int(args.max_words):
            yield f"Sentence {n}: {len(s)} words"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--min-ease", default="60")
    parser.add_argument("--max-grade", default="10")
    parser.add_argument("--max-words", default="25")
    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except ValueError as error:
        print(
            "Invalid input:",
            str(error)
            if str(error)
            in ("Missing or duplicate CSV columns", "Row width", "Missing rows", "SLA")
            else "check format and limits",
        )
        errors += 1
    except (OSError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
