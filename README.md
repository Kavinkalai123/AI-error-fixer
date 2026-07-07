# AI Error Fixing App

A Python RAG application using LangChain, LangGraph, and Chroma to ingest source code and logs, then answer error-fix prompts.

## Features

- Ingest code files and log files
- Build a persistent vector store with Chroma
- Use LangChain retrieval-based QA for debugging recommendations
- Orchestrate ingestion and query flow with LangGraph
- Expose a simple FastAPI HTTP API

## Setup

1. Create and activate the Python virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure Groq via Hugging Face inference:

   ```bash
   set HUGGINGFACEHUB_API_TOKEN=your_token_here
   set GROQ_REPO_ID=groq/llama2
   set HF_EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
   ```

   or use a `.env` file with those values.

## Running the API

```bash
uvicorn app:app --reload
```

## API Endpoints

- `POST /fix` — ingest source code, logs, and an error prompt, then return a solution explanation and debugging recommendation.
- `POST /query` — ask a follow-up error question against the existing vector store and receive a solution-oriented response.

## Example payload for `/fix`

```json
{
  "source_files": [
    {
      "path": "app.py",
      "language": "python",
      "content": "print('hello')\n"
    },
    {
      "path": "main.js",
      "language": "javascript",
      "content": "console.log('hello');\n"
    }
  ],
  "logs": "Traceback (most recent call last): ...",
  "query": "Why am I getting a KeyError?"
}
```
