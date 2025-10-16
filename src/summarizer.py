"""
src/summarizer.py - Local summarizer & ranker (no OpenAI)
Uses Hugging Face models for summarization and embeddings.

Usage:
  python src/summarizer.py --limit 10 --query "graph neural networks" --use-embeddings
"""

import sqlite3
import argparse
import numpy as np
from numpy.linalg import norm
from transformers import pipeline
from sentence_transformers import SentenceTransformer

DB_PATH = "data/papers.db"

def fetch_papers(limit=20):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, title, authors, abstract, published FROM papers ORDER BY published DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    papers = []
    for r in rows:
        papers.append({
            "id": r[0],
            "title": r[1],
            "authors": r[2],
            "abstract": r[3] or "",
            "published": r[4],
        })
    return papers

def cosine_sim(a, b):
    return float(np.dot(a, b) / (norm(a)*norm(b) + 1e-10))

def main(limit, query, use_embeddings):
    print("⚙️ Loading models... this might take a minute the first time.")
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    embedder = SentenceTransformer("all-MiniLM-L6-v2") if use_embeddings else None

    papers = fetch_papers(limit)
    print(f"📄 Fetched {len(papers)} papers from DB.")

    query_emb = embedder.encode([query])[0] if use_embeddings and query else None
    results = []

    for p in papers:
        text = (p["title"] or "") + ". " + (p["abstract"] or "")
        # Summarize abstract
        try:
            summary = summarizer(text, max_length=120, min_length=30, do_sample=False)[0]["summary_text"]
        except Exception:
            summary = text[:200] + "..."

        # Split into one-liner and paragraph
        one_line = summary.split(".")[0].strip() + "."
        paragraph = summary.strip()

        # Compute similarity score (optional)
        score = None
        if use_embeddings and query_emb is not None:
            paper_emb = embedder.encode([text])[0]
            score = cosine_sim(query_emb, paper_emb)

        results.append({
            "id": p["id"],
            "title": p["title"],
            "authors": p["authors"],
            "published": p["published"],
            "one_liner": one_line,
            "paragraph": paragraph,
            "score": score
        })

    # Sort if scoring used
    if use_embeddings and query_emb is not None:
        results = sorted(results, key=lambda x: x["score"] or 0, reverse=True)

    # Print top results
    print("\n=== SUMMARIES ===\n")
    for r in results[:10]:
        print(f"📘 {r['title']}")
        print(f"👩‍🔬 {r['authors']}")
        print(f"🧠 {r['one_liner']}")
        if r["score"] is not None:
            print(f"📈 Relevance: {r['score']:.3f}")
        print("-" * 80)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--query", type=str, default="")
    ap.add_argument("--use-embeddings", action="store_true")
    args = ap.parse_args()
    main(args.limit, args.query, args.use_embeddings)
