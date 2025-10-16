from sqlalchemy.orm import sessionmaker
from fetcher import engine, Paper, SessionLocal

def print_some():
    session = SessionLocal()
    rows = session.query(Paper).order_by(Paper.id.desc()).limit(5).all()
    for r in rows:
        print(f"{r.id} | {r.arxiv_id} | {r.title[:120]} ... | published: {r.published}")
    session.close()

if __name__ == "__main__":
    print_some()