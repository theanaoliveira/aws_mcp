FROM python:3.11
WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code from src directory
COPY src/ .

# Expose port 8000
EXPOSE 8001

# Roda apenas o MCP server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
