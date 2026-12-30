# English readability lint

Measure Flesch Reading Ease, Flesch-Kincaid Grade and sentence length in English prose.

## Input and scope

Use Markdown or plain text. Defaults are min-ease 60, max-grade 10 and max-words 25 per sentence. Scores use English vowel groups with a silent e adjustment. Simple Markdown headings, backtick code and link destinations are skipped. Periods, question marks, exclamation marks and paragraph breaks split sentences. Abbreviations, unusual spelling and complex markup can skew estimates.

## Workflow

Set path to the input in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/readability-lint-action@v1
        id: audit
        with:
          path: data/input.md
          min-ease: "60"
          max-grade: "10"
          max-words: "25"
```

## Local check

```sh
python3 check.py tests/sample.md
python3 -m unittest discover -s tests -v
```

## Reference

[aintAI](https://aintai.io/) | [Usage guide](https://blureshot.github.io/readability-lint-action/)

MIT license. See [LICENSE](LICENSE).
