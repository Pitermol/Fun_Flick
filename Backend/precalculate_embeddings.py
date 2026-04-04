import sqlite3
import torch
from sentence_transformers import SentenceTransformer
import pickle
import sys

def precalculate_embeddings(db_path="items.db", output_path="embeddings.pkl"):
    print(f"Loading SentenceTransformer model...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device=device)

    print(f"Connecting to DB {db_path}...")
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("SELECT id, description, tags FROM activities")
    items = cur.fetchall()

    embeddings_cache = {}
    print(f"Calculating embeddings for {len(items)} items...")
    
    for i, item in enumerate(items):
        text = str(item["description"]) + ". " + str(item["tags"])
        embeddings_cache[item["id"]] = model.encode(text)
        if (i + 1) % 50 == 0:
            print(f"Processed {i + 1}/{len(items)} items...")

    print(f"Saving embeddings to {output_path}...")
    with open(output_path, "wb") as f:
        pickle.dump(embeddings_cache, f)

    con.close()
    print("Done!")

if __name__ == "__main__":
    precalculate_embeddings()
