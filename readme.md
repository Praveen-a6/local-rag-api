# Local-First Enterprise RAG Engine

A production-grade, resource-constrained, local-first Retrieval-Augmented Generation (RAG) system built entirely with open-source tools. This architecture operates completely on local consumer hardware with zero data leakage, zero external API token costs, and high-speed vector retrieval capabilities.

## System Architecture

The application implements a **Decoupled Microservice Architecture** to separate the high-concurrency web application layer from the heavy machine learning inference engine.

```mermaid
graph TD
    User([User / Browser]) -->|HTTP Request| Streamlit[Streamlit Frontend Portal]
    Streamlit -->|REST API Payload| FastAPI[FastAPI Backend Engine]
    
    subgraph Docker Container Network
        FastAPI -->|Asyncpg Connection Pool| PostgreSQL[(PostgreSQL + pgvector)]
    end
    
    subgraph Local Host Machine
        FastAPI -->|Async HTTPX Bridge| Ollama[Ollama Model Daemon]
        Ollama -->|CPU-Optimized Inference| Qwen[Qwen2.5:0.5B-Instruct]
    end
```

### Key Engineering Features
Data Contract Guardrails: Built using structural Pydantic v2 data validation schemas to intercept and sanitize inputs at the API gateway before executing heavy mathematical embedding matrices.

Resilient Database Layer: Implements asynchronous connection pooling via asyncpg within the FastAPI application lifespan state to guarantee connection reusability and avoid thread starvation under load.

Vector Optimization: Documents are converted into dense 384-dimensional floating-point vectors locally using the all-MiniLM-L6-v2 SentenceTransformer model and committed into a PostgreSQL database utilizing the pgvector extension.

Decoupled Local Inference: Text generation is offloaded asynchronously over a non-blocking httpx.AsyncClient channel crossing the container network bridge to a local native Ollama service processing CPU-optimized quantized open-weights models.

### Project Directory Structure
Plaintext
Local_Rag_Api/
│
├── src/
│   ├── __init__.py
│   ├── config.py         # Type-safe environment management via pydantic-settings
│   ├── database.py       # Asyncpg connection pooling configurations
│   ├── ingest.py         # SentenceTransformers loading & vector storage logic
│   └── main.py           # FastAPI application logic and lifespan hooks
│
├── App.py                # Interactive Streamlit frontend dashboard portal
├── Dockerfile            # Container image blueprint with PyTorch-CPU optimizations
├── docker-compose.yml    # Unified multi-container orchestrator manifest
└── requirements.txt      # Pinpointed package dependency configuration file


### Local Installation & Deployment
Prerequisites
Docker Desktop installed and running on your host machine.

Ollama installed on your host machine (Download Ollama).

Step 1: Run the Ollama Background Service
Open your host terminal and download the highly optimized instruction micro-model:

ollama run qwen2.5:0.5b

Once downloaded, you can type /exit. The service will continue running as a daemon in your system tray on port 11434.

Step 2: Initialize the Container Stack
Clone this repository, navigate to the root directory, and launch the multi-container environment via Docker Compose:

docker compose up

Note: The system contains MLOps build optimizations that automatically force-inject the light wheel/cpu index variant of PyTorch, keeping the overall footprint small and avoiding massive CUDA packages.

When initialization completes, you will see the following confirmation logs:

Database connection pool established successfully.

Uvicorn running on http://0.0.0.0:8000

Step 3: Run the Streamlit User Interface
Open a separate terminal window on your host machine, install the package interface layer, and execute the Streamlit portal script:

pip install streamlit httpx
streamlit run app.py


### Verifying Data Flow & Features
Open your browser and navigate to the local portal at http://localhost:8501.

Knowledge Ingestion: Paste structured text documents (e.g., product specifications, corporate documents, or resumes) inside the input panel and trigger the ingestion pipeline.

Grounded Generation: Submit a targeted search query. The application will compute vector similarity metrics using native Cosine Distance tracking (<=>), extract the top matching records, pass them down the host bridge network, and return a clean, fully synthesized contextual response.

### Technical Performance Profile & Production Justification
Zero Leakage Security Compliance: Processes corporate telemetry files without routing text bytes across commercial cloud networks, fulfilling strict on-prem privacy guidelines.

Query Latency Minimization: Decoupling embedding storage from generative models keeps raw indexing workflows executing within sub-50ms metrics.

Deterministic Cost Structure: Bypasses usage pricing metrics, unlocking infinite scaling for internal applications at zero incremental operational expenditure.


<img width="1581" height="455" alt="image" src="https://github.com/user-attachments/assets/32abe944-2375-407f-b25c-c5157fccdf4e" />

<img width="1575" height="700" alt="image" src="https://github.com/user-attachments/assets/046cbca4-4971-4f2c-8179-6e3bea370fee" />

