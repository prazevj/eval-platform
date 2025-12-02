# 🤖 Agentic Workflow Application

A comprehensive multi-agent workflow application integrating **LangGraph**, **CrewAI**, **RAG** (Retrieval-Augmented Generation), **Vector Database**, **MCP** (Model Context Protocol), and **Langfuse** observability with a clean Streamlit interface.

## ✨ Features

### 🔄 LangGraph Workflows
- **Research Workflow**: Multi-step research with planning, gathering, and synthesis
- **Analysis Workflow**: Data analysis with insights generation
- Langfuse tracing for all workflow steps

### 👥 CrewAI Workflows  
- **Research Team**: Collaborative agents (Researcher → Analyst → Writer)
- **Analysis Team**: Multi-agent analysis with business insights
- Agent activity monitoring and collaboration tracking

### 📚 RAG Application
- PDF document upload and processing
- Intelligent document chunking with overlap
- Semantic search using vector database
- Question-answering with source attribution
- Full Langfuse tracing for RAG queries

### 🤖 Multi-LLM Support
- **Azure OpenAI** (Primary)
- **Google Gemini** (Optional)
- **Cohere** (Optional)
- Dynamic provider selection

### 🔍 Langfuse Integration
- Complete observability for all agent operations
- Trace LangGraph workflows, CrewAI crews, and RAG queries
- Generation metrics and performance monitoring

### ⚙️ Modern UI
- Clean Streamlit interface
- Settings page for API configuration
- Real-time logging and status displays
- Connection testing for all services

## 📋 Prerequisites

- **Option 1 (Docker)**: Docker and Docker Compose installed
- **Option 2 (Local)**: Python 3.9 or higher
- API keys for desired services (Azure OpenAI, Gemini, Cohere, Langfuse)

## 🚀 Quick Start

### 🐳 Docker Deployment (Recommended)

The easiest way to run the application:

```bash
# 1. Clone/navigate to project
cd agentic-workflow-app

# 2. Create .env from template
cp .env.template .env

# 3. Edit .env and add your API keys
# Required: LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY
# Required: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY
# Optional: GOOGLE_API_KEY, COHERE_API_KEY

# 4. Run the setup script (builds and starts everything)
./docker-start.sh

# OR manually:
docker-compose up -d

# 5. Access the app at http://localhost:8501
```

**Docker Commands:**
```bash
# View logs
docker-compose logs -f

# Stop application
docker-compose down

# Rebuild after code changes
docker-compose up -d --build

# Remove all data (vector DB and uploads)
docker-compose down -v
```

---

### 💻 Local Installation

### 1. Clone or Navigate to Project

```bash
cd agentic-workflow-app
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the template and fill in your API keys:

```bash
cp .env.template .env
```

Edit `.env` and add your API keys:

```env
# Required for Langfuse
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com

# Required for Azure OpenAI (Primary LLM)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4

# Optional: Google Gemini
GOOGLE_API_KEY=your-google-api-key

# Optional: Cohere
COHERE_API_KEY=your-cohere-api-key
```

### 5. Run the Application

```bash
streamlit run src/ui/main.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### ⚙️ Settings Page

1. Navigate to **Settings** in the sidebar
2. Configure your API keys for:
   - Langfuse (observability)
   - Azure OpenAI or other LLM providers
   - Vector database settings
   - MCP servers (optional)
3. Test connections to verify configuration
4. Save your settings

### 🔄 LangGraph Workflows

**Research Workflow:**
1. Select "Research Workflow"
2. Enter your research topic
3. Click "Start Research"
4. View results in Plan → Findings → Summary tabs

**Analysis Workflow:**
1. Select "Analysis Workflow"
2. Paste your data/text
3. Choose analysis type
4. Click "Start Analysis"
5. Review detailed analysis, insights, and summary

### 👥 CrewAI Workflows

**Research Team:**
1. Select "Research Team"
2. Enter research topic
3. Deploy the collaborative agent team
4. Watch agents work together: Researcher → Analyst → Writer

**Analysis Team:**
1. Select "Analysis Team"
2. Provide data to analyze
3. Deploy the team for technical and business analysis

### 📚 RAG Application

**Upload Documents:**
1. Navigate to RAG Application
2. Upload one or more PDF files
3. Click "Process Documents"
4. Wait for chunking and embedding

**Ask Questions:**
1. Enter your question about the uploaded documents
2. Select LLM provider
3. Click "Get Answer"
4. View answer with source citations

## 🏗️ Architecture

```
src/
├── agents/          # LangGraph and CrewAI workflows
├── config/          # Settings and LLM provider management
├── integrations/    # Langfuse, Vector DB, MCP
├── rag/            # PDF processing, embeddings, QA chain
├── ui/             # Streamlit interface
│   ├── pages/      # Individual pages
│   └── components/ # Reusable UI components
└── utils/          # Logging and helpers
```

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `LANGFUSE_PUBLIC_KEY` | Langfuse public key | Recommended |
| `LANGFUSE_SECRET_KEY` | Langfuse secret key | Recommended |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint | Yes (if using Azure) |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI key | Yes (if using Azure) |
| `GOOGLE_API_KEY` | Google Gemini API key | Optional |
| `COHERE_API_KEY` | Cohere API key | Optional |
| `DEFAULT_LLM_PROVIDER` | Default LLM (azure/gemini/cohere) | Yes |
| `RAG_CHUNK_SIZE` | Document chunk size | No (default: 1000) |
| `RAG_CHUNK_OVERLAP` | Chunk overlap | No (default: 200) |
| `RAG_TOP_K_RESULTS` | Number of retrieval results | No (default: 5) |

### LLM Providers

**Azure OpenAI:**
- Requires Azure subscription and deployed models
- Best for production use
- Configurable deployment names

**Google Gemini:**
- Free tier available
- Quick to set up
- Good for testing

**Cohere:**
- Alternative LLM provider
- Simple API integration

### Vector Database

Uses **ChromaDB** for vector storage:
- No external dependencies
- Runs locally
- Data persisted in `./data/chromadb`

## 📊 Langfuse Dashboard

After running workflows:

1. Go to [Langfuse Dashboard](https://cloud.langfuse.com)
2. View traces for:
   - LangGraph workflow steps
   - CrewAI agent interactions
   - RAG queries and retrievals
3. Monitor performance metrics
4. Debug agent behavior

## 🐳 Docker Details

### Container Architecture

- **Base Image**: Python 3.11-slim
- **Port**: 8501 (Streamlit)
- **Health Check**: Built-in monitoring
- **Restart Policy**: Unless stopped

### Data Persistence

Docker volumes ensure your data persists across container restarts:

```
./data/chromadb  → Vector database storage
./data/uploads   → Uploaded PDF files
./.env          → Configuration (mounted read-only)
```

### Environment Variables

All environment variables from `.env` are automatically loaded. You can also override them in `docker-compose.yml`:

```yaml
environment:
  - LANGFUSE_HOST=https://cloud.langfuse.com
  - DEFAULT_LLM_PROVIDER=azure
  - LOG_LEVEL=INFO
```

---

## 🛠️ Development

### Project Structure

- **Core Infrastructure**: Settings, Langfuse, LLM clients
- **Agent Frameworks**: LangGraph and CrewAI implementations
- **RAG Components**: PDF processing, embeddings, QA chain
- **UI**: Streamlit pages and components

### Adding New Workflows

1. Create workflow function in `agents/langgraph_workflows.py` or `agents/crew_workflows.py`
2. Add `@trace_operation` decorator for Langfuse tracing
3. Create UI page or add to existing page
4. Update navigation in `main.py`

## 🐛 Troubleshooting

**Docker Issues:**
- **Container won't start**: Check logs with `docker-compose logs -f`
- **Port already in use**: Change port in `docker-compose.yml` (e.g., `"8502:8501"`)
- **Permission errors**: Ensure `data/` directories have correct permissions
- **Health check failing**: Wait 30-60 seconds for app initialization
- **Changes not reflected**: Rebuild with `docker-compose up -d --build`
- **Reset everything**: `docker-compose down -v && docker-compose up -d --build`

**LLM Connection Issues:**
- Verify API keys in Settings page
- Use "Test Connection" buttons
- Check Azure deployment names match your deployments

**Langfuse Not Logging:**
- Verify public and secret keys
- Check Langfuse host URL
- Ensure internet connectivity

**PDF Processing Errors:**
- Ensure PDFs are text-based (not scanned images)
- Check file permissions in `data/uploads/`

**Vector DB Issues:**
- Delete `data/chromadb/` to reset
- Ensure sufficient disk space

## 📝 License

This project is provided as-is for demonstration purposes.

## 🤝 Contributing

This is a template application. Feel free to fork and customize for your needs!

## 📧 Support

For issues:
1. Check the Troubleshooting section
2. Review Langfuse traces for errors
3. Check application logs in the UI

---

**Built with:** LangGraph, CrewAI, Langfuse, Streamlit, ChromaDB, and multiple LLM providers
