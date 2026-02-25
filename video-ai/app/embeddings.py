import ollama

EMBED_MODEL = "all-minilm:l6-v2"

def create_embedding(text: str) -> list[float]:
    response = ollama.embed(model=EMBED_MODEL, input=text)
    return response.embeddings[0]