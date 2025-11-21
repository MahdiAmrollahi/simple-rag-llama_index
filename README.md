# LlamaIndex Document Pipeline

This repo turns everything inside `data/` into a searchable knowledge base. `indexing.py` ingests the files, chunkifies them, enriches metadata (file name, relative path, category, etc.), and persists a `VectorStoreIndex`. `retriever.py` reloads that index, attaches Gemini + HuggingFace embeddings, and answers questions while showing the references it used.

---

## Requirements & Installation

1. **Python**: 3.10+ recommended.
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   The list includes the core pieces you need:
   - `llama-index` + the HuggingFace/Gemini extras
   - `huggingface-hub`
   - `google-generativeai`
   - `python-dotenv`
   - document readers such as `python-pptx`, `docx2txt`, `PyMuPDF`, etc.

3. **Environment variables**:
   - Create a `.env` file (or export variables in your shell) with:
     ```
     GEMINI_API_KEY=your_google_generative_ai_key
     ```
   - `retriever.py` loads this key via `python-dotenv`.

---

## Project Layout

| Path / File | Purpose |
|-------------|---------|
| `data/` | Raw documents (PDF, DOCX, PPTX, TXT, MD, …). |
| `indexing.py` | Ingests everything under `data/`, chunks with `SentenceSplitter`, enriches metadata, builds a `VectorStoreIndex`, and persists it to `index_paragraph/`. Run this whenever the source docs change. |
| `retriever.py` | Loads the saved index, configures Gemini (`Settings.llm`) + HuggingFace embeddings (`Settings.embed_model`), creates a query engine with `similarity_top_k=10`, and prints the response plus references. Adjust the `query` string to ask different questions. |
| `index_paragraph/` | Persisted index directory produced by `indexing.py` (ignored by git). |
| `.gitignore` | Filters caches, virtualenvs, build artifacts, and persisted indexes. |
| `requirements.txt` | Locked dependency list for reproducible installs. |

---

## Usage

### 1. Build / refresh the index
```bash
python indexing.py
```
What happens:
- Files in `data/` are read through `SimpleDirectoryReader`.
- Chunks (~512 tokens with 50 overlap) are produced via `SentenceSplitter`.
- Each chunk receives metadata:
  - `file_name`, `file_type`, `category`
  - `reference` + `file_path` (relative to `data/`)
  - `source = "local_data"` and `title`
- A `VectorStoreIndex` is created and persisted in `index_paragraph/`.

### 2. Ask questions over the index
```bash
python retriever.py
```
Default behavior:
- Loads `index_paragraph/` using `StorageContext`.
- Sets Gemini (`gemini-2.5-flash`) as the LLM and `BAAI/bge-small-en-v1.5` as the embedding model.
- Builds a query engine with `similarity_top_k=10`, `response_mode="compact"`, `include_sources=True`.
- Runs the sample query (`tell me about LSTM…`) and prints both the response and cited references.

To customize:
- Edit the `query` string in `retriever.py`.
- Change `similarity_top_k`, `response_mode`, or switch models in `Settings`.

---

## Tips & Notes

- Re-run `python indexing.py` whenever you add or modify files in `data/`.
- The `index_paragraph/` folder can get large; it stays out of git thanks to `.gitignore`.
- If you need multiple indexes (summary-level, hybrid retrieval, etc.), duplicate the pattern used in `indexing.py` and persist to a different directory.
- Feel free to extend `retriever.py` with router logic, rerankers, or structured outputs as your use case grows.

Happy experimenting!

