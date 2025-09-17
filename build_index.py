import logging
from app.services.rag_service import build_and_persist_index

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    """
    This script builds the knowledge graph index from scraped data and persists it to disk.
    It should be run once during setup, or whenever the knowledge base needs to be updated.
    """
    build_and_persist_index()
    # try:
    #     build_and_persist_index()
    #     print("")
    # except Exception as e:
    #     logging.error(f"An error occurred during the index building process: {e}")
    #     logging.error("Please ensure your .env file is set up correctly with a valid GROQ_API_KEY.")

if __name__ == "__main__":
    main()