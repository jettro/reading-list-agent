# Use uv's ARM64 Python base image
FROM --platform=linux/arm64 ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app

# Copy uv files
COPY pyproject.toml uv.lock README.md ./

# Install dependencies (including strands-agents)
RUN uv sync --frozen --no-cache

# Copy complete folder structure
COPY main.py ./

# Expose port
EXPOSE 8080

# Set environment variables (can be overridden at runtime)
ENV MODEL_ID="anthropic.claude-3-5-sonnet-20240620-v1:0"
ENV REGION_NAME="eu-central-1"

# Run application
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]