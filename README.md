# 🧠 **AI Research Analyst**
### *Automating how analysts read, rank, and summarize research papers.*

</div>

---

## 🚀 **Overview**
**AI Research Analyst** is a modular AI pipeline that:
- ⚡ Fetches latest papers from **arXiv**
- 💾 Stores them in a lightweight **SQLite** database  
- 🧠 Summarizes abstracts using **Hugging Face Transformers**  
- 📊 Ranks relevance via **Sentence Embeddings**

> Think of it as a research assistant that reads and prioritizes papers for you.

---

## ⚙️ **Tech Stack**
| Category | Tools |
|-----------|-------|
| **Language** | Python 3.10+ |
| **Core Libraries** | `transformers`, `sentence-transformers`, `torch`, `arxiv`, `sqlite3` |
| **Models** | `facebook/bart-large-cnn`, `all-MiniLM-L6-v2` |
| **Infra Ready** | Compatible with cron jobs / Streamlit UI |

---

## 🧩 **Pipeline Architecture**
[ Fetch Papers ] → [ Store in DB ] → [ Summarize ] → [ Rank by Relevance ]
- `fetcher.py` → pulls new research from arXiv  
- `summarizer.py` → generates short summaries & relevance scores  
- Output: clean, ranked summaries ready for dashboards or export  

---

## ✨ **Key Highlights**
✅ Modular 4-step architecture *(fetch → store → summarize → rank)*  
✅ Runs fully **offline** (no paid APIs)  
✅ Generates **one-liner + paragraph summaries**  
✅ Embedding-based **semantic similarity** ranking  
✅ Designed for **extensibility** — plug in OpenAI, LangChain, or dashboards  

---

## 💡 **Example Output**
```bash
📘 InternVLA-M1: A Spatially Guided Vision-Language-Action Framework
👩‍🔬 Xinyi Chen et al.
🧠 Unified framework for spatial grounding and robot control.
📈 Relevance: 0.82
```
--- 
## 🏗️ **Setup**
# Install dependencies
```bash
pip install arxiv transformers sentence-transformers torch
```
# Step 1: Fetch papers
```bash
python src/fetcher.py
```
# Step 2: Summarize and rank
```bash
python src/summarizer.py --limit 10 --query "vision-language models" --use-embeddings
```
## 🚧 **Next Extensions**

🖥️ Interactive web dashboard (Streamlit / React)

📚 Multi-source paper ingestion (Semantic Scholar, CrossRef)

🔎 Vector DB (FAISS / Chroma) for semantic search

🤖 Integration with RAG / Agent pipelines
