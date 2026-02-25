import ollama

EMBED_MODEL = "all-minilm:l6-v2"

def create_embedding(text: str) -> list[float]:
    response = ollama.embed(model=EMBED_MODEL, input=text)
    # print(f"Created embedding for text: '{text}' with length {len(response.embeddings[0])}: result sample: {response.embeddings[0][:5]}...")
    return response.embeddings[0]