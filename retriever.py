from llama_index.core import StorageContext, load_index_from_storage, Settings
from llama_index.llms.gemini import Gemini
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from dotenv import load_dotenv
import os

load_dotenv()

Settings.llm = Gemini(model="gemini-2.5-flash", api_key=os.getenv("GEMINI_API_KEY"))
Settings.embed_model = HuggingFaceEmbedding("BAAI/bge-small-en-v1.5")

storage = StorageContext.from_defaults(persist_dir="index_paragraph/")
index = load_index_from_storage(storage)

query_engine = index.as_query_engine(
    similarity_top_k=10,
    response_mode="compact",
    include_sources=True
)

query = "tell me about LSTM and diffrent GAN and show the references"
response = query_engine.query(query)

print(response)


