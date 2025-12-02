# 🐳 Docker Deployment - Quick Reference

## Quick Start (3 Steps)

```bash
# 1. Create and configure .env
cp .env.template .env
# Edit .env with your API keys

# 2. Run the app
./docker-start.sh

# 3. Open browser
# http://localhost:8501
```

---

## Docker Commands

### Startup
```bash
# Build and start
docker-compose up -d

# Build with fresh image
docker-compose up -d --build

# Start in foreground (see logs)
docker-compose up
```

### Monitoring
```bash
# View logs (live)
docker-compose logs -f

# Check status
docker-compose ps

# Health check
docker-compose ps | grep healthy
```

### Stopping
```bash
# Stop containers (keep data)
docker-compose down

# Stop and remove volumes (delete all data!)
docker-compose down -v
```

### Maintenance
```bash
# Restart application
docker-compose restart

# Rebuild after code changes
docker-compose up -d --build

# Shell into container
docker exec -it agentic-workflow-app bash

# View resource usage
docker stats agentic-workflow-app
```

---

## Data Persistence

All data is stored in local directories and mounted as volumes:

```
./data/chromadb/     Vector database (persists documents)
./data/uploads/      Uploaded PDF files
./.env               Configuration file (mounted read-only)
```

**To reset:**
```bash
# Option 1: Delete volumes
docker-compose down -v

# Option 2: Delete data directories
rm -rf data/chromadb data/uploads
```

---

## Port Configuration

Default port: `8501`

To change port, edit `docker-compose.yml`:
```yaml
ports:
  - "8080:8501"  # Access on http://localhost:8080
```

---

## Environment Variables

In `docker-compose.yml`, you can override .env values:

```yaml
environment:
  - LANGFUSE_HOST=https://your-langfuse-instance.com
  - DEFAULT_LLM_PROVIDER=gemini
  - LOG_LEVEL=DEBUG
  - RAG_CHUNK_SIZE=1500
```

---

## Troubleshooting

### Container won't start
```bash
docker-compose logs -f
```

### Port already in use
```bash
# Check what's using port 8501
lsof -i :8501

# Or change port in docker-compose.yml
```

### Permission errors
```bash
# Fix data directory permissions
chmod -R 755 data/
```

### Fresh start
```bash
# Complete reset
docker-compose down -v
rm -rf data/
./docker-start.sh
```

### Image size too large
```bash
# Prune unused Docker data
docker system prune -a
```

---

## Production Deployment

For production, consider:

1. **Use specific versions** in `requirements.txt`
2. **Set resource limits** in `docker-compose.yml`:
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '2'
         memory: 4G
   ```

3. **Use environment-specific .env files**
4. **Enable HTTPS** with a reverse proxy (nginx, Caddy)
5. **Set up monitoring** with Langfuse dashboards
6. **Regular backups** of `data/` directory

---

## Multi-Container Setup

To add services (e.g., Redis for caching):

```yaml
services:
  agentic-app:
    # ... existing config
    depends_on:
      - redis
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

---

## Health Checks

Built-in health check monitors Streamlit:
- **Interval**: 30 seconds
- **Timeout**: 10 seconds  
- **Retries**: 3
- **Start period**: 10 seconds

Check status:
```bash
docker inspect agentic-workflow-app | grep -A 10 Health
```
