from sentence_transformers import SentenceTransformer

import evalcorpus

MODEL_ID= "BAAI/bge-small-en-v1.5"
EXPECTED_DIM = 384

def test_package_imports():
    assert evalcorpus.__name__ == "evalcorpus"

def test_encode_one_sentence_returns_vector_of_model_dim():
    model = SentenceTransformer(MODEL_ID)
    vector = model.encode("How do I roll back a deployment?")
    assert vector.shape == (EXPECTED_DIM,)