---
title: K8s Retrieval Bench
emoji: 🏃
colorFrom: yellow
colorTo: green
sdk: gradio
sdk_version: 6.34.0
python_version: '3.12'
app_file: app.py
pinned: false
license: mit
short_description: Compare BM25, dense, hybrid and reranked retrieval on Kubern
---

# K8s Retrieval Bench

Compares BM25, dense, hybrid and reranked retrieval on the Kubernetes documentation,
scored against a hand-labelled question set.

Source code: [nickellair/K8s_Retrieval_Bench](https://github.com/nickellair/K8s_Retrieval_Bench).
This Space is deployed from the `space/` folder of that repo by a GitHub Action, so make
changes there rather than here: edits made directly to this Space are overwritten on
the next deploy.

## Attribution

The corpus is the [Kubernetes documentation](https://github.com/kubernetes/website),
© The Kubernetes Authors, licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The app's code is MIT.
