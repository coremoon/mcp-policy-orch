FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY agents/compliance_agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/compliance_agent/agent.py .

CMD ["python", "agent.py"]
