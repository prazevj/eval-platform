FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create data directory with proper permissions
RUN mkdir -p /app/data && chmod 777 /app/data

# Expose ports
EXPOSE 8501 8000

# Run supervisor or script to launch both?
# For simplicity in this setup, we'll use a script or just rely on docker-compose to override command
# But let's set a default command that can be overridden
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
