# Installation Guide

## System Requirements

### Hardware
- **CPU:** 2+ cores (4+ recommended)
- **RAM:** 4GB minimum (8GB recommended)
- **Disk:** 5GB free space
- **Network:** Internet connection for Docker image pulls

### Software
- **OS:** macOS 10.15+, Ubuntu 20.04+, Windows 10/11 with WSL2
- **Docker:** 20.10+ with Docker Compose
- **Runtime:** Bash 4.0+ (for test scripts)
- **Tools:** curl, nc (netcat)

### Docker Components
```
- Docker Engine 20.10+
- Docker Compose 1.29+
- Docker Buildkit (recommended)
```

**Check versions:**
```bash
docker --version
docker-compose --version
bash --version
```

---

## 📦 Installation Steps

### 1. Clone Repository

```bash
cd /path/to/projects
git clone https://github.com/yourusername/mcp-policy-orch.git
cd mcp-policy-orch
```

### 2. Verify Structure

```bash
# Should see these directories
ls -la
# Expected:
# - agents/
# - control-plane/
# - docs/
# - monitoring/
# - docker-compose.yml
# - test_system.sh
# - README.md
```

### 3. Environment Setup

**Create `.env` file (optional):**
```bash
cat > .env << EOF
# Logging
RUST_LOG=info

# OPA
OPA_SERVER_URL=http://opa-server:8181

# Agents
CONTROL_PLANE_URL=http://control-plane:3000

# Monitoring
PROMETHEUS_CONFIG=/etc/prometheus/prometheus.yml

# Grafana
GF_SECURITY_ADMIN_PASSWORD=admin
GF_SECURITY_ADMIN_USER=admin
EOF
```

### 4. Build Docker Images

```bash
# Build all services
docker-compose build

# Expected output:
# Building mcp-control-plane ...
# Building mcp-data-guard-agent ...
# Building mcp-risk-agent ...
# Building mcp-compliance-agent ...
# Building mcp-research-agent ...
```

**Build times:**
- Control Plane (Rust): 3-5 minutes
- Agents (Python): 1-2 minutes each
- Total: 10-15 minutes first time
- Subsequent builds: 2-5 minutes (cached)

### 5. Start Services

```bash
# Start all 9 services
docker-compose up -d

# Or with logs
docker-compose up

# Wait for initialization
# Should see:
# ✅ mcp-opa-server running
# ✅ mcp-redis ready
# ✅ mcp-control-plane healthy
```

**Wait 15-20 seconds** for all services to be ready.

### 6. Verify Installation

```bash
# Check all containers are running
docker ps -a

# Expected: 9 containers all with "Up" status
```

---

## ✅ Installation Verification

### Health Checks

**1. Control Plane Health**
```bash
curl http://localhost:3000/health
# Expected: {"status":"healthy","version":"0.2.0-opa",...}
```

**2. OPA Health**
```bash
nc -z localhost 8181
# Expected: Success (exit code 0)
```

**3. Redis Health**
```bash
docker exec mcp-redis redis-cli ping
# Expected: PONG
```

**4. Prometheus Health**
```bash
curl http://localhost:9090/-/healthy
# Expected: 200 OK
```

**5. Grafana Health**
```bash
curl http://localhost:3001/api/health
# Expected: 200 OK
```

### Full Test Suite
```bash
# Run all tests (12 tests, should all pass)
./test_system.sh

# Expected output:
# ✅ ALL TESTS PASSED!
# Tests Passed: 12
# Pass Rate: 100%
```

---

## 🔧 Configuration

### OPA Configuration

**Location:** `control-plane/policies/`

**Policy files:**
- `agent_control.rego` - Access control rules
- `data_governance.rego` - GDPR compliance
- `eu_ai_act.rego` - AI Act compliance

**Changes take effect:**
- Immediately (no rebuild needed!)
- OPA watches directory for changes

### Control Plane Configuration

**Environment variables:**
```bash
RUST_LOG=info              # Log level
OPA_SERVER_URL=http://opa-server:8181  # OPA endpoint
```

**Ports:**
- 3000 - HTTP API
- Internal only: Redis, agents

### Agent Configuration

**Environment variables per agent:**
```bash
CONTROL_PLANE_URL=http://control-plane:3000  # Registration endpoint
```

**Ports (internal only):**
- 8001 - Research Agent
- 8002 - Compliance Agent
- 8003 - Risk Agent
- 8004 - Data Guard Agent

### Monitoring Configuration

**Prometheus:**
- Port: 9090
- Config: `monitoring/prometheus.yml`
- Scrapes: Control Plane metrics every 15s

**Grafana:**
- Port: 3001
- Username: admin
- Password: admin
- Auto-loads datasources from provisioning

---

## 🚀 Docker Compose Services

### Service Architecture

```yaml
9 Services Total:
├── opa-server          (Port 8181) - Policy engine
├── control-plane       (Port 3000) - HTTP API
├── research-agent              - Data research
├── compliance-agent            - GDPR compliance
├── risk-agent                  - Risk assessment
├── data-guard-agent            - PII detection
├── redis               (Port 6379) - Cache
├── prometheus          (Port 9090) - Metrics
└── grafana             (Port 3001) - Dashboards
```

### Service Dependencies

```
grafana
  ↓
prometheus → control-plane → opa-server
                     ↓
        (research, compliance, risk, data-guard agents)
```

---

## 📊 Ports Reference

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| Control Plane | 3000 | HTTP | Main API |
| OPA | 8181 | HTTP | Policy engine |
| Redis | 6379 | TCP | Cache store |
| Prometheus | 9090 | HTTP | Metrics |
| Grafana | 3001 | HTTP | Dashboards |

**All ports exposed on localhost** (127.0.0.1)

---

## 🛑 Common Issues & Fixes

### Issue 1: Port Already in Use
```bash
# Error: bind: address already in use
# Solution: Stop conflicting service or change port

# Find process using port
lsof -i :3000

# Kill process
kill -9 <PID>

# Or change port in docker-compose.yml
ports:
  - "3001:3000"  # Map to 3001 instead
```

### Issue 2: Docker Daemon Not Running
```bash
# Error: Cannot connect to Docker daemon

# macOS:
open -a Docker

# Linux:
sudo systemctl start docker

# Verify:
docker ps
```

### Issue 3: Out of Memory
```bash
# Error: OOMKilled or memory limit exceeded

# Increase Docker desktop memory:
# Docker → Preferences → Resources → Memory: 8GB+

# Or limit per service:
services:
  control-plane:
    mem_limit: 1g
```

### Issue 4: OPA Policy Errors
```bash
# Error: rego_parse_error in OPA logs

# Check policy syntax:
docker logs mcp-opa-server | grep error

# Solution:
# 1. Check control-plane/policies/*.rego files
# 2. Verify Rego syntax (no future.keywords imports)
# 3. Restart OPA: docker-compose restart mcp-opa-server
```

### Issue 5: Agents Not Registering
```bash
# Error: Agents list is empty

# Check:
1. Control Plane is running: curl http://localhost:3000/health
2. Agents are running: docker ps | grep agent
3. Agent logs: docker logs mcp-data-guard-agent

# Solution:
# Restart agents:
docker-compose restart mcp-data-guard-agent mcp-risk-agent \
  mcp-compliance-agent mcp-research-agent
```

---

## 🧹 Cleanup & Maintenance

### Stop Services
```bash
# Stop all services (keep volumes)
docker-compose stop

# Remove all containers
docker-compose down

# Remove everything including volumes
docker-compose down -v
```

### Clean Docker
```bash
# Remove unused images
docker image prune

# Remove all stopped containers
docker container prune

# Full cleanup (careful!)
docker system prune -a --volumes
```

### View Logs
```bash
# Real-time logs for all services
docker-compose logs -f

# Logs for specific service
docker-compose logs -f mcp-control-plane

# Last 100 lines
docker-compose logs --tail=100
```

### Restart Service
```bash
# Restart one service
docker-compose restart mcp-control-plane

# Rebuild and restart
docker-compose up -d --build mcp-control-plane
```

---

## 📈 Production Deployment

### Kubernetes Deployment

**Example deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-control-plane
spec:
  replicas: 3
  selector:
    matchLabels:
      app: mcp-control-plane
  template:
    metadata:
      labels:
        app: mcp-control-plane
    spec:
      containers:
      - name: control-plane
        image: mcp-policy-orch-control-plane:latest
        ports:
        - containerPort: 3000
        env:
        - name: OPA_SERVER_URL
          value: http://opa-server:8181
        livenessProbe:
          httpGet:
            path: /health
            port: 3000
          initialDelaySeconds: 10
          periodSeconds: 10
```

### Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml mcp
```

### Nginx Reverse Proxy

```nginx
upstream control_plane {
    server localhost:3000;
}

server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://control_plane;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🔒 Security Hardening

### 1. TLS/HTTPS
```bash
# Generate self-signed cert
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365

# Update docker-compose for HTTPS
```

### 2. Authentication
```bash
# Add API key validation to Control Plane
# Implement JWT tokens
# RBAC for agents
```

### 3. Network Isolation
```yaml
# Use custom bridge network
networks:
  mcp-network:
    driver: bridge
    driver_opts:
      com.docker.network.bridge.enable_ip_masquerade: "false"
```

### 4. Resource Limits
```yaml
services:
  control-plane:
    mem_limit: 1g
    cpus: '2'
```

---

## 📝 Pre-Deployment Checklist

- [ ] Docker & Docker Compose installed
- [ ] Repository cloned
- [ ] `.env` file configured (if needed)
- [ ] Ports 3000, 8181, 6379, 9090, 3001 available
- [ ] 4GB+ RAM available
- [ ] 5GB+ disk space available
- [ ] Internet connection (for image pulls)
- [ ] All `docker build` commands completed
- [ ] All containers running: `docker ps`
- [ ] Health checks passing: `./test_system.sh`
- [ ] API responding: `curl http://localhost:3000/health`

---

## 🚀 Quick Start After Installation

```bash
# 1. Verify everything
./test_system.sh

# 2. Run first analysis
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "test@example.com"}'

# 3. Open Grafana dashboard
open http://localhost:3001

# 4. View OPA policies
ls -la control-plane/policies/

# 5. Check logs
docker-compose logs -f mcp-control-plane
```

---

**Installation Guide Version:** 2.0 (OPA Integrated)  
**Last Updated:** December 13, 2025  
**Status:** ✅ Production Ready
