# Project report

This folder contains the LaTeX source for the FAA wildlife-strike seminar report.
Notebook-generated figures are referenced directly from `../outputs/figures`, so
the report must be built within the repository rather than as a standalone folder.

## Build locally

A TeX distribution with pdfLaTeX, Biber, and `latexmk` is required.

```sh
make pdf
```

The generated document is written to `build/main.pdf`.

| Command | Purpose |
| --- | --- |
| `make pdf` | Build the report |
| `make watch` | Rebuild when a source file changes |
| `make check` | Check the LaTeX source with ChkTeX |
| `make count` | Estimate the character count of report prose |
| `make clean` | Remove generated files |

## Folder layout

```text
report/
├── assets/          # Report-specific diagrams, seal, and signature
├── frontmatter/     # Abstract, tools statement, and declaration
├── sections/        # Main report sections
├── main.tex         # Document entry point
├── metadata.tex     # Title-page and PDF metadata
├── references.bib   # Bibliography
└── reportstyle.sty  # Shared visual style

outputs/figures/     # Notebook-generated figures referenced by the report
```

Run the build from this directory, or from the repository root with:

```sh
make -C report pdf
```
