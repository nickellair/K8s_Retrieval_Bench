# Corpus snapshot

The pinned copy of the Kubernetes documentation that every question and label in this project refers to. `src/evalcorpus/fetch.py` reads this file and fetches exactly the SHA below, never the current branch head.

## Pin

| Field       | Value                                      |
| ----------- | ------------------------------------------ |
| Repository  | https://github.com/kubernetes/website      |
| Branch      | `release-1.37`                             |
| Commit SHA  | `d443828423edf828d2ce50f05c2d394357c99bf9` |
| Commit date | 2026-12-16                                 |
| Fetched     | 2026-12-24                                 |
| Language    | English only (`content/en`)                |

## What is in `data/raw/`

Copied unchanged from the clone, which is not kept. `data/raw/` is gitignored.

| Folder               | Source                | Files                                        |
| -------------------- | --------------------- | -------------------------------------------- |
| `data/raw/docs/`     | `content/en/docs`     | 1,806 (1,738 markdown pages)                 |
| `data/raw/examples/` | `content/en/examples` | 430 (mostly YAML pulled in by `code_sample`) |
| `data/raw/includes/` | `content/en/includes` | 6 (snippets pulled in by `include`)          |

Left out: every non-English tree, and the English `blog`, `careers`, `community`, `partners`, `releases`, `training` and `case-studies` content. `content/en/_common-resources` is an empty headless stub.

## License and attribution

The Kubernetes documentation is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0). The repository's `LICENSE` file is the CC BY 4.0 text.

Attribution text for the dataset card:

> Corpus: Kubernetes documentation, © The Kubernetes Authors, from https://github.com/kubernetes/website at branch `release-1.37`, commit `d443828423edf828d2ce50f05c2d394357c99bf9`. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Section text was extracted and reformatted; questions and relevance labels are original to this project.
