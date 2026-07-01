FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-fetch BGE model weights during the build phase (network allowed)
# This prevents ConnectionErrors during Stage 3 execution (network disabled)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-en-v1.5')"

COPY . .

CMD ["python", "main.py"]
