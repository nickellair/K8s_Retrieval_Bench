"""Gradio UI for the K8s Retrieval Bench Space.

Keep this file a thin UI: retrieval and scoring logic belongs in the evalcorpus
package, so the Space runs the same code the evaluation measures.
"""

import gradio as gr
import torch
from sentence_transformers import SentenceTransformer

import evalcorpus

try:
    # Preinstalled on ZeroGPU Spaces. Off a Space the decorator does nothing.
    import spaces

    gpu = spaces.GPU
except ImportError:

    def gpu(fn):
        return fn


MODEL_ID = "BAAI/bge-small-en-v1.5"


def pick_device() -> str:
    if torch.cuda.is_available():  # ZeroGPU Space
        return "cuda"
    if torch.backends.mps.is_available():  # Apple silicon
        return "mps"
    return "cpu"


# Load once at startup, outside any @gpu function. ZeroGPU runs each @gpu call
# in a separate worker, so a model loaded inside one would reload on every call.
model = SentenceTransformer(MODEL_ID, device=pick_device())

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


@gpu
def embed(text: str) -> str:
    """Checks the deployment end to end: package import, torch and the embedding model."""
    if not text.strip():
        return "Type a question first."
    vector = model.encode(text, normalize_embeddings=True)
    head = ", ".join(f"{x:.3f}" for x in vector[:5])
    return (
        f"`{MODEL_ID}` on `{model.device}` → {vector.shape[0]}-dim vector: [{head}, …]"
    )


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
