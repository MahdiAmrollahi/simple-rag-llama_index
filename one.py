from pathlib import Path
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.node_parser import SentenceSplitter
DATA_DIR = Path("data").resolve()

documents = SimpleDirectoryReader(DATA_DIR).load_data()
print("📄 Total raw documents:", len(documents))

Settings.embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

parser = SentenceSplitter(chunk_size=512, chunk_overlap=50)
nodes = parser.get_nodes_from_documents(documents)
print("🧩 Total chunks created:", len(nodes))

for node in nodes:
    raw_path = node.metadata.get("file_path", "")
    file_path = None

    if raw_path:
        try:
            file_path = Path(raw_path).resolve()
        except Exception:
            file_path = None

    if file_path:
        try:
            relative_path = file_path.relative_to(DATA_DIR)
        except ValueError:
            relative_path = file_path.name
    else:
        relative_path = "unknown"

    if isinstance(relative_path, Path):
        file_name = relative_path.name
        file_ext = relative_path.suffix.lower().replace(".", "")
        reference = str(relative_path)
    else:
        file_name = relative_path
        file_ext = ""
        reference = relative_path

    if file_ext in ["pdf", "docx"]:
        category = "paper"
    elif file_ext in ["pptx"]:
        category = "slides"
    else:
        category = "notes"

    node.metadata.update({
        "file_name": file_name,
        "file_type": file_ext,
        "category": category,
        "source": "local_data",
        "reference": reference,
        "file_path": reference,
        "title": file_name.replace(f".{file_ext}", "")
    })

print(nodes[0].metadata)

paragraph_index = VectorStoreIndex(nodes)
paragraph_index.storage_context.persist("index_paragraph/")
