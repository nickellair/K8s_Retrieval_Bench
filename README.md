<h1 align="center">K8s_Retrieval_Bench</h1>

<p align="center">
  <b>Measuring which retrieval method actually works, and where.</b><br>
  BM25, dense, hybrid and reranked retrieval scored on one hand-labelled eval set, so the differences are real and not noise.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Status-Building%20the%20eval%20corpus-orange?style=for-the-badge" alt="Status: building the eval corpus">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License: MIT"></a>
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/uv-managed-DE5FE9?style=for-the-badge&logo=uv&logoColor=white" alt="uv">
  <img src="https://img.shields.io/badge/Hugging%20Face-Hub-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="Hugging Face Hub">
  <img src="https://img.shields.io/badge/sentence--transformers-bge--small-FF6F00?style=for-the-badge" alt="sentence-transformers">
</p>

---

## What this is

A test bench for retrieval in RAG systems. It compares keyword search (BM25), dense
embeddings, hybrid fusion of the two, and a reranker on top, all against the same
corpus and the same questions.

## The aim

Retrieval comparisons are only as good as their labels and their corpus. An easy corpus
makes every method look the same; missing labels make good retrievers look bad. So the
project starts with the eval set, not the pipeline:

- **Corpus:** the Kubernetes documentation (CC BY 4.0), pinned to one commit. Its
  concepts overlap across many pages, and it is full of exact terms such as flags and API
  fields, so keyword and semantic search should each win on different questions.
- **Ground truth:** about 150 hand-written questions labelled at section level, split
  into a dev set and a held-out test set.
- **Pilot gate:** 25 questions first. If BM25 and dense retrieval do not score
  differently on them, the corpus is too easy and gets replaced before full labelling.
- **Format:** BEIR-compatible files on the Hugging Face Hub, so any later work loads the
  set with one call.

## Roadmap

| Stage | What                                                     | Status                              |
| ----- | -------------------------------------------------------- | ----------------------------------- |
| 1     | Eval corpus and ground-truth question set                | **In progress**: project setup done |
| 2     | Retrieval pipeline: BM25, dense, hybrid fusion, reranker | Not started                         |
| 3     | Eval harness: metrics, significance tests, reports       | Not started                         |

## Getting started

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 and every dependency.

```bash
uv sync                # install
cp .env.example .env   # optional: HF_TOKEN, or run `uv run hf auth login`
uv run pytest          # smoke test: the embedding model loads and encodes
```

## Repository layout

| Path                                 | What it is                          |
| ------------------------------------ | ----------------------------------- |
| [`src/evalcorpus/`](src/evalcorpus/) | The corpus and ground-truth package |
| [`tests/`](tests/)                   | Tests, run with `uv run pytest`     |

## Licence

Code: [MIT](LICENSE). The Kubernetes documentation used as the corpus is CC BY 4.0, by
The Kubernetes Authors.

---

<p align="center"><i>Label first, then measure.</i></p>
