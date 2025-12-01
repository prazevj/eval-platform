#!/bin/bash

echo "=========================================="
echo "  Setup OpenAI Embeddings"
echo "=========================================="

if [ -z "$1" ]; then
    echo "Please provide your OpenAI API Key:"
    read -s api_key
else
    api_key=$1
fi

if [ -z "$api_key" ]; then
    echo "❌ Error: API Key is required."
    exit 1
fi

echo ""
echo "🚀 Switching to OpenAI embeddings..."
echo "This will re-ingest all your existing documents."
echo ""

# Run the python script inside the container
docker exec eval-platform-backend-1 python3 scripts/switch_to_openai.py "$api_key"

echo ""
echo "✅ Done! You are now using OpenAI embeddings."
