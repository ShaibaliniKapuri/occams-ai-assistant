# occams_chatbot

## Architecture Diagram

```
+-------------------+      +-------------------+      +-------------------+
|   User Interface  | ---> |   Flask Backend   | ---> |   RAG Service     |
| (HTML/JS/CSS)     |      |   (routes.py)     |      | (Vector DB, LLM)  |
+-------------------+      +-------------------+      +-------------------+
         |                        |                          |
         v                        v                          v
+-------------------+      +-------------------+      +-------------------+
|   Scraper         | ---> |   Knowledge Base  | ---> |   Storage         |
| (occamsadvisory)  |      | (Text/DB/JSON)    |      | (Vector/Graph)    |
+-------------------+      +-------------------+      +-------------------+
```

## Key Design Choices & Trade-offs

- **Retrieval-Augmented Generation (RAG):**  
  Combines LLM responses with context from a local knowledge base for improved accuracy. This reduces hallucinations but requires regular updates and careful management of vector storage.

- **Local Data Storage:**  
  All scraped and processed data is stored locally (JSON, SQLite). This avoids third-party data exposure but increases operational complexity and requires robust error handling for file/database access.

## Threat Model

- **PII Flow:**  
  The system does not collect or store user PII. All queries are processed anonymously. Scraped data from occamsadvisory.com is public and stored locally.  
  **Mitigation:**  
  No user registration or tracking. No external transmission of user data.

## Scraping Approach

- **Data Collection:**  
  The scraper module fetches public content from occamsadvisory.com, parses relevant sections, and structures them into a knowledge base (text and vector store).

- **Structuring:**  
  Data is chunked, embedded, and indexed for fast retrieval during chatbot interactions.

## Failure Modes & Graceful Degradation

- **Scraping Failure:**  
  If scraping fails, the system falls back to the last known good knowledge base. Users are notified of stale data.

- **LLM/API Downtime:**  
  If the LLM or API is unavailable, the chatbot returns a friendly error message and disables advanced features. Basic FAQ retrieval remains available.

## What Was Not Built & Why

- **User Authentication & OTP:**  
  Not implemented to avoid handling PII and third-party dependencies.
- **External API Integrations:**  
  Not included to keep the system self-contained and privacy-preserving.

## Unsafe Answers & Gaming Risks

- **Prompt Injection:**  
  The system could be gamed via adversarial queries. Input sanitization and output filtering are in place, but further improvements are needed.

- **Hallucinations:**  
  If the LLM is down, fallback answers may be less accurate.

## Extending to OTP Verification (Without PII Leaks)

- **Approach:**  
  Use in-house SMS/email gateways with one-time tokens stored locally and purged after verification. Never transmit or store user phone/email externally; use hashed tokens and short expiry.

---

## How to Run the Flask Application

### 1. Create a Virtual environment and Install Dependencies

```bash
python -m venv .venv
```

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

The application uses external LLMs (e.g., OpenAI), create a `.env` file in the project root and add your API key:

```
OPENAI_API_KEY=your_openai_api_key_here
```

Refer to your LLM provider's documentation to generate and obtain the API key.

### 3. Build the Knowledge Base

Run the scraper to collect and index data from occamsadvisory.com:

```bash
python -m app.services.scraper
```

```bash
python build_index.py
```

### 4. Start the Flask Application

```bash
python run.py
```

The chatbot will be available at `http://localhost:5000`.

### 5. Interact with the Chatbot

Open your browser and navigate to `http://localhost:5000` to use the chatbot interface.

---

**Note:**
- Ensure your API keys are valid and the `.env` file is present if using LLM services.
- If scraping or LLM services are unavailable, the chatbot will gracefully degrade and notify users.
