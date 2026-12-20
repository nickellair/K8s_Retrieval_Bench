"""Gradio UI for the K8s Retrieval Bench Space.

Keep this file a thin UI: retrieval and scoring logic belongs in the evalcorpus
package, so the Space runs the same code the evaluation measures.
"""

from functools import cache

import gradio as gr
from sentence_transformers import SentenceTransformer

import evalcorpus

MODEL_ID = "BAAI/bge-small-en-v1.5"

STATUS = """
# K8s Retrieval Bench

Compares **BM25**, **dense**, **hybrid** and **reranked** retrieval on the Kubernetes
documentation, scored against a hand-labelled question set.

| Stage | What | Status |
| ----- | ---- | ------ |
| 1 | Eval corpus and ground-truth question set | In progress |
| 2 | Retrieval pipeline: BM25, dense, hybrid fusion, reranker | Not started |
| 3 | Eval harness: metrics, significance tests, reports | Not started |

The side-by-side retrieval comparison appears here once stage 2 is done.
"""


@cache
def model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_ID, device="cpu")


def embed(text: str) -> str:
    """Checks the deployment end to end: package import, torch and the embedding model."""
    if not text.strip():
        return "Type a question first."
    vector = model().encode(text, normalize_embeddings=True)
    head = ", ".join(f"{x:.3f}" for x in vector[:5])
    return f"`{MODEL_ID}` → {vector.shape[0]}-dim vector: [{head}, …]"


with gr.Blocks(title="K8s Retrieval Bench") as demo:
    gr.Markdown(STATUS)
    with gr.Accordion("Deployment check: embed a question", open=False):
        question = gr.Textbox(
            label="Question", value="How do I roll back a deployment?"
        )
        gr.Button("Embed").click(embed, question, gr.Markdown())
    gr.Markdown(f"<sub>evalcorpus package: `{evalcorpus.__name__}`</sub>")

if __name__ == "__main__":
    demo.launch()
