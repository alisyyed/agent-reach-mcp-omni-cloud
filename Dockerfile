FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends git curl ca-certificates ffmpeg python3-venv nodejs npm && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv && UV_NATIVE_TLS=true uv tool install https://github.com/Panniantong/Agent-Reach/archive/refs/heads/main.zip || true
ENV PATH="/root/.local/bin:${PATH}"
RUN agent-reach setup || true
COPY . /app
ENV PORT=8787
EXPOSE 8787
CMD ["sh", "-c", "python3 cloud_mcp_server.py --host 0.0.0.0 --port ${PORT:-8787}"]
