# Farsi Text Care

A small, dependency-free command-line helper for spotting common Persian text consistency issues in Markdown and plain-text files.

## Checks

- Arabic ي and ك characters often mistyped in Persian text
- Spaces around the zero-width non-joiner
- Repeated spaces and trailing whitespace

The tool reports locations and suggested replacements. With --fix, it applies the mechanical fixes to files you pass in. Review changes with Git before committing.

## Requirements

Python 3.10 or newer. No third-party packages are needed.

## Usage

    python src/farsicare.py README.md notes.txt
    python src/farsicare.py --fix README.md

The tool reads UTF-8 files only and does not recurse into directories. It is not a spellchecker or grammar checker; it does not judge whether a sentence is correct.

## Contributing

Issues and pull requests with clear before/after examples are welcome.

## License

MIT. See LICENSE.
