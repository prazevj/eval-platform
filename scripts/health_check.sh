#!/bin/bash

echo "=================================================="
echo "  RAG & Evaluation Platform - Health Check"
echo "=================================================="
echo ""

# Check Docker containers
echo "📦 Docker Containers Status:"
docker ps --format "table {{.Names}}\t{{.Status}}" | grep eval-platform

echo ""
echo "=================================================="
echo ""

# Check ChromaDB
echo "🗄️  ChromaDB Collections:"
docker exec eval-platform-backend-1 python3 -c "
import chromadb
client = chromadb.HttpClient(host='chromadb', port=8000)
collections = client.list_collections()
for coll in collections:
    data = coll.get()
    print(f'  ✓ {coll.name}: {len(data[\"documents\"])} documents')
" 2>/dev/null

echo ""
echo "=================================================="
echo ""

# Check enabled metrics
echo "📊 Enabled Evaluation Metrics:"
docker exec eval-platform-backend-1 python3 -c "
import db
db.init_db()
session = next(db.get_db())
metrics = session.query(db.MetricConfig).filter(db.MetricConfig.enabled == True).all()
for m in metrics:
    print(f'  ✓ {m.name} ({m.framework})')
" 2>/dev/null

echo ""
echo "=================================================="
echo ""

# Check embedding provider
echo "🔢 Active Embedding Provider:"
docker exec eval-platform-backend-1 python3 -c "
from services.settings_service import settings_service
config = settings_service.load_settings()
provider = config.get('active_embedding_provider', 'Not set')
print(f'  Provider: {provider}')
embeddings = settings_service.get_embeddings()
print(f'  Type: {type(embeddings).__name__}')
" 2>/dev/null

echo ""
echo "=================================================="
echo ""

echo "🧪 Testing RAG Query on 'demo' collection:"
docker exec eval-platform-backend-1 python3 -c "
from services.rag_app_service import query_rag
import warnings
warnings.filterwarnings('ignore')
result = query_rag('What is this document about?', 'demo')
print(f'  Answer length: {len(result[\"answer\"])} characters')
print(f'  Contexts retrieved: {len(result[\"contexts\"])}')
print(f'  Sample: {result[\"answer\"][:150]}...')
" 2>/dev/null

echo ""
echo "=================================================="
echo ""
echo "✅ Health check complete!"
echo ""
echo "Next steps:"
echo "  1. Open http://localhost:3000 in your browser"
echo "  2. Go to 'Chat with your Data'"
echo "  3. Try querying the 'demo' collection"
echo "  4. Click 'Evaluate' to run evaluation metrics"
echo ""
