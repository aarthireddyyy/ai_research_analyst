"""
Fetch latest papers from arXiv and store into SQLite (SQLAlchemy).
Run: python src/fetcher.py
"""
import os
import sys
import json
from datetime import datetime
from typing import List

import arxiv
import yaml
from sqlalchemy import (
    Column, Integer, String, Text, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load env/config
load_dotenv()
BASE_DIR = "C:/ai_research_analyst"  # project root
CONFIG_PATH = os.path.join(BASE_DIR, "configs", "config.yaml")
if not os.path.exists(CONFIG_PATH):
    print("Missing config.yaml. Copy config.sample.yaml to config.yaml and edit.")
    print(CONFIG_PATH)
    sys.exit(1)

with open(CONFIG_PATH, "r") as fh:
    cfg = yaml.safe_load(fh)

DB_PATH = cfg.get("database", {}).get("path", "./data/papers.db")
DB_URI = f"sqlite:///{DB_PATH}"

# SQLAlchemy setup
Base = declarative_base()

class Paper(Base):
    __tablename__ = "papers"
    id = Column(Integer, primary_key=True)
    arxiv_id = Column(String, unique=True, index=True, nullable=False)
    title = Column(Text)
    authors = Column(Text)
    abstract = Column(Text)
    pdf_url = Column(Text)
    published = Column(String)  # ISO date string
    fetched_at = Column(String)  # ISO datetime
    relevance_score = Column(Integer, nullable=True)
    relevance_rationale = Column(Text, nullable=True)
    summary_one_line = Column(Text, nullable=True)
    summary_paragraph = Column(Text, nullable=True)
    summary_json = Column(Text, nullable=True)
    raw = Column(Text, nullable=True)

engine = create_engine(DB_URI, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

def arxiv_query_to_papers(query: str, max_results: int = 10):
    """
    Uses `arxiv` package to search and return results as a list of dicts.
    """
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )
    results = []
    for r in search.results():
        res = {
            "arxiv_id": r.get_short_id(),
            "title": r.title,
            "authors": ", ".join([a.name for a in r.authors]),
            "abstract": r.summary,
            "pdf_url": r.pdf_url,
            "published": r.published.isoformat() if r.published else None,
            "raw": json.dumps({
                "entry_id": r.entry_id,
                "primary_category": r.primary_category,
                "categories": r.categories
            })
        }
        results.append(res)
    return results

def save_papers(papers: List[dict]):
    session = SessionLocal()
    created = 0
    skipped = 0
    for p in papers:
        existing = session.query(Paper).filter_by(arxiv_id=p["arxiv_id"]).first()
        if existing:
            skipped += 1
            continue
        paper = Paper(
            arxiv_id=p["arxiv_id"],
            title=p["title"],
            authors=p["authors"],
            abstract=p["abstract"],
            pdf_url=p["pdf_url"],
            published=p["published"],
            fetched_at=datetime.utcnow().isoformat(),
            raw=p.get("raw")
        )
        session.add(paper)
        created += 1
    session.commit()
    session.close()
    print(f"Saved {created} new papers, skipped {skipped} existing ones.")

def main():
    query = cfg.get("fetch", {}).get("query", "cat:cs.AI")
    max_results = cfg.get("fetch", {}).get("max_results", 10)
    print(f"Running arXiv query: {query} (max: {max_results})")
    papers = arxiv_query_to_papers(query=query, max_results=max_results)
    print(f"Fetched {len(papers)} results from arXiv.")
    save_papers(papers)

if __name__ == "__main__":
    main()