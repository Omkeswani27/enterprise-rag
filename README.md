# 🏢 Enterprise RAG Assistant

**A secure, context-aware Retrieval-Augmented Generation (RAG) system enforcing Role-Based Access Control (RBAC).**

Built with **FastAPI, Streamlit, ChromaDB, and GPT-4o Mini**.

![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Docker](https://img.shields.io/badge/docker-ready-brightgreen)

---

## ✨ Features

- 🔐 **Strict RBAC** – Department and classification-based document access (Finance, Engineering, Admin)
- 📚 **Multi-source ingestion** – PDFs, CSVs, JSON logs with metadata tagging
- ⚡ **Hybrid retrieval** – Vector Search + BM25 + Reciprocal Rank Fusion + Cross-Encoder Reranker
- 🧠 **Grounded answers** – GPT-4o Mini generates responses only from retrieved context
- 📎 **Source citations** – Every answer includes traceable citations
- 📊 **Confidence scores** – Transparent relevance estimation
- 📝 **Audit logging** – Queries, users, timestamps, and sources stored in SQLite
- 🖥️ **Interactive UI** – Streamlit frontend with chat history, confidence meter, and citation panel
- 🐳 **Docker-ready** – One-command deployment with Docker Compose

---

# 📐 Architecture

```mermaid
flowchart LR

A[Streamlit Frontend]
B[FastAPI Backend]
C[RBAC Engine]
D[Query Router]
E[Hybrid Retriever<br/>BM25 + Vector Search]
F[ChromaDB]
G[GPT-4o Mini]
H[Audit Logger]
I[SQLite]
J[Enterprise Data Sources]

A --> B
B --> C
C --> D
D --> E
E --> F
E --> J
E --> G
G --> B
B --> H
H --> I
B --> A
```

### Architecture Flow

1. User submits a query through Streamlit.
2. FastAPI receives the request.
3. RBAC validates user permissions.
4. Query Router selects relevant data sources.
5. Hybrid Retriever performs semantic + keyword search.
6. Retrieved context is sent to GPT-4o Mini.
7. Answer is generated with citations and confidence score.
8. Audit logs are stored in SQLite.
9. Response is returned to the frontend.

---

# 👥 User Roles & Access

| User | Department | Access |
|--------|------------|---------|
| alice | finance | Financial data only |
| bob | engineering | Engineering reports and public files |
| admin | all | Full access including audit logs |

---

# 🚀 Quick Start

## 1. Clone the Repository

```bash
git clone https://github.com/your-org/enterprise-rag.git
cd enterprise-rag
```

## 2. Configure Environment Variables

Create a `.env` file:

```env
OPENAI_API_KEY=sk-your-key-here
```

---

## 3. Install Dependencies

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

---

## 4. Generate Synthetic Enterprise Data

```bash
python backend/init_data.py
```

This generates:

- Finance reports
- Engineering reports
- Compliance documents
- Sales CSV files
- Employee records
- JSON audit logs
- User-role mappings

---

## 5. Ingest Data into ChromaDB

```bash
python backend/ingest.py
```

This will:

- Parse documents
- Chunk content
- Generate embeddings
- Store vectors in ChromaDB

---

## 6. Launch Backend

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

---

## 7. Launch Frontend

Open another terminal:

```bash
streamlit run frontend/app.py
```

Frontend URL:

```text
http://localhost:8501
```

Login as:

- alice
- bob
- admin

---

# 🐳 Docker Deployment

Run the complete stack:

```bash
docker-compose up --build
```

Services:

| Service | URL |
|----------|-----|
| Backend | http://localhost:8000 |
| Frontend | http://localhost:8501 |

---

# 🧪 Running Tests

```bash
pytest backend/test_backend.py
```

---

# 📝 Example Queries

| Query | Expected Result |
|---------|----------------|
| What was Q2 revenue? | Alice sees revenue; Bob is denied |
| Summarize the engineering report | Bob and Admin can access |
| Who modified database settings? | Admin only |
| List all employees | Public access |

---

# 📚 Tech Stack

| Layer | Technology |
|---------|------------|
| Backend API | FastAPI |
| Frontend | Streamlit |
| Vector Store | ChromaDB |
| Embeddings | BAAI/bge-small-en-v1.5 |
| LLM | GPT-4o Mini |
| Hybrid Search | BM25 + Vector Search |
| Reranking | Sentence Transformers |
| Document Processing | LangChain, PyMuPDF |
| Audit Logging | SQLite |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |

---

# 📂 Repository Structure

```text
enterprise-rag/
│
├── backend/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── ingest.py
│   ├── retriever.py
│   ├── router.py
│   ├── rbac.py
│   ├── generator.py
│   ├── audit.py
│   └── test_backend.py
│
├── data/
│   ├── pdfs/
│   ├── csv/
│   └── logs/
│
├── vectordb/
│
├── frontend/
│   └── app.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

# 🚢 Cloud Deployment

## Render

1. Connect GitHub repository
2. Deploy using Docker
3. Add environment variable:

```env
OPENAI_API_KEY=your-key
```

---

## Railway

1. Import GitHub project
2. Enable Docker deployment
3. Configure environment variables

---

## AWS EC2

Install Docker:

```bash
sudo yum install docker -y
sudo service docker start
```

Clone repository:

```bash
git clone https://github.com/your-org/enterprise-rag.git
cd enterprise-rag
```

Create environment file:

```bash
echo "OPENAI_API_KEY=sk-xxxx" > .env
```

Run containers:

```bash
docker-compose up -d --build
```

Open ports:

- 8000
- 8501

in the EC2 Security Group.

---

# 🤝 Contributing

Pull requests are welcome.

For major changes, please open an issue first to discuss your proposal.

---

# 📄 License

MIT License © 2026 Om Keswani

---

# ⭐ Support

If you found this project useful, consider giving it a star.

Built with ❤️ to demonstrate production-grade AI engineering and secure enterprise RAG systems.
