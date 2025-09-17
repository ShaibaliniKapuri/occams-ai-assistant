import os
import time
import logging
from llama_index.core import (
    SimpleDirectoryReader,
    KnowledgeGraphIndex,
    Settings,
    StorageContext,
    load_index_from_storage
)
from llama_index.core.graph_stores import SimpleGraphStore
from llama_index.llms.openai_like import OpenAILike
#from llama_index.llms.groq import Groq
from llama_index.embeddings.langchain import LangchainEmbedding
from langchain_community.embeddings import HuggingFaceEmbeddings

from app.services.scraper import scrape_website, KNOWLEDGE_FILE_PATH

# --- Configuration ---
OPENAILIKE_API_KEY = os.getenv("OPENAILIKE_API_KEY")
PERSIST_DIR = os.path.join("data", "storage")
REQUEST_DELAY_SECONDS = 2  # Delay between API calls to avoid rate limiting
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def build_and_persist_index():
    """
    Builds the knowledge graph index from the scraped data and saves it to disk.
    This is a one-time, potentially long-running process.
    """
    if not os.path.exists(KNOWLEDGE_FILE_PATH):
        logging.info("Knowledge base file not found. Scraping website...")
        if not scrape_website():
            logging.error("Scraping failed. Aborting index build.")
            return

    logging.info("Loading documents for indexing...")
    documents = SimpleDirectoryReader( r'C:\Users\user\Downloads\occams_chatbot\data').load_data()

    logging.info("Setting up LlamaIndex settings...")
    Settings.llm = OpenAILike(model="meta-llama/llama-3.3-70b-instruct:free",api_base="https://openrouter.ai/api/v1",
    api_key=OPENAILIKE_API_KEY)
    embed_model = LangchainEmbedding(
        HuggingFaceEmbeddings(model_name="thenlper/gte-large")
    )
    Settings.chunk_size = 700

    graph_store = SimpleGraphStore()
    storage_context = StorageContext.from_defaults(graph_store=graph_store)

   

    logging.info("Building the Knowledge Graph Index. This will take a few minutes...")
    index = KnowledgeGraphIndex.from_documents(
        documents=documents,
        max_triplets_per_chunk= 2,
        storage_context=storage_context,
        embed_model = embed_model,
        include_embeddings=True,
    )
    # return index 
    #time.sleep(REQUEST_DELAY_SECONDS)  # Respect rate limits

    logging.info(f"Persisting index to disk at: {PERSIST_DIR}")
    storage_context.persist(persist_dir=PERSIST_DIR)
    logging.info("Index built and persisted successfully.")


class KnowledgeGraphRAG:
    """
    This class loads a pre-built knowledge graph index and provides a query interface.
    It does NOT build the index itself.
    """
    def __init__(self):
        self.query_engine = None
        self._load_index()

    def _load_index(self):
        """Loads the pre-built index from the persistence directory."""
        if not os.path.exists(PERSIST_DIR):
            raise FileNotFoundError(
                f"Index not found at {PERSIST_DIR}. "
                f"Please run 'python build_index.py' to build it first."
            )

        logging.info("Loading existing index from storage...")
        Settings.llm = OpenAILike(model="meta-llama/llama-3.3-70b-instruct:free",api_base="https://openrouter.ai/api/v1",
        api_key=OPENAILIKE_API_KEY)
        Settings.embed_model = LangchainEmbedding(
            HuggingFaceEmbeddings(model_name="thenlper/gte-large")
        )

        storage_context = StorageContext.from_defaults(persist_dir=PERSIST_DIR, graph_store=SimpleGraphStore())
        index = load_index_from_storage(storage_context)
        
        self.query_engine = index.as_query_engine(
            include_text=True,
            response_mode="tree_summarize",
            embedding_mode="hybrid",
            similarity_top_k=5,
        )
        logging.info("Index loaded successfully.")

    def query(self, user_question):
        # (This method remains the same)
        if not self.query_engine:
            return "The AI assistant is not available at the moment. Please try again later."
        
        message_template = (
            f"<|system|>Please review the following context and check if it includes relevant information or mentions of the keywords provided in the Question."
            f"If the context lacks relevant details, respond with 'I don't know.' If relevant information is found, answer the Question in a helpful manner, "
            f"and include any source or references available in the context to support your answer."
            f"<|user|>Question: {user_question}\nHelpful Answer (with case references where applicable):</s>"
        )
        
        try:
            response = self.query_engine.query(message_template)
            return response.response.split("<|assistant|>")[-1].strip()
        except Exception as e:
            logging.error(f"Error querying RAG service: {e}")
            return "I'm currently unable to answer questions. However, I can still help you with onboarding."

# --- Singleton Initialization ---
# The app will try to create an instance. If it fails because the index isn't built,
# it will set it to None and print a helpful message.
try:
    rag_service_instance = KnowledgeGraphRAG()
except FileNotFoundError:
    rag_service_instance = None
    print("\n" + "="*50)
    print("FATAL: Knowledge graph index not found.")
    print("Please run the following command once to build it:")
    print("python build_index.py")
    print("="*50 + "\n")