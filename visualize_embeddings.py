import chromadb
import umap
import plotly.graph_objects as go
import numpy as np

# Load persistent ChromaDB
client = chromadb.PersistentClient(path="./chroma_data")
collection = client.get_or_create_collection(name="videos")

# Fetch all data
result = collection.get(include=["embeddings", "metadatas", "documents"])

ids = result["ids"]
embeddings = np.array(result["embeddings"])
metadatas = result["metadatas"]

# Print all stored records
print(f"\n{'='*60}")
print(f"Total records in ChromaDB: {len(ids)}")
print(f"Embedding dimension: {embeddings.shape[1]}")
print(f"{'='*60}\n")

for i, (id_, meta) in enumerate(zip(ids, metadatas)):
    print(f"[{i+1}] ID: {id_}")
    print(f"     Title : {meta.get('title', 'N/A')}")
    print(f"     Link  : {meta.get('link', 'N/A')}")
    print()

# Build hover text
hover_texts = [
    f"<b>{m.get('title')}</b><br>ID: {id_}<br>{m.get('link')}"
    for id_, m in zip(ids, metadatas)
]
titles = [m.get("title", id_) for m, id_ in zip(metadatas, ids)]

# Reduce to 3D with UMAP
reducer = umap.UMAP(n_components=3, random_state=42)
coords = reducer.fit_transform(embeddings)

# Interactive 3D scatter plot
fig = go.Figure(data=[go.Scatter3d(
    x=coords[:, 0],
    y=coords[:, 1],
    z=coords[:, 2],
    mode="markers+text",
    text=titles,
    textposition="top center",
    marker=dict(
        size=6,
        color=list(range(len(titles))),
        colorscale="Viridis",
        opacity=0.85,
        showscale=True,
    ),
    hovertemplate="%{customdata}<extra></extra>",
    customdata=hover_texts,
)])

fig.update_layout(
    title=f"ChromaDB Video Embeddings — 3D UMAP ({len(ids)} videos)",
    scene=dict(
        xaxis_title="UMAP-1",
        yaxis_title="UMAP-2",
        zaxis_title="UMAP-3",
    ),
    margin=dict(l=0, r=0, b=0, t=40),
)

fig.show()
