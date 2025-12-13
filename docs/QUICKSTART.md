# Quick Start Guide

Get the MCP Policy Orchestrator up and running in **5 minutes**.

---

## ⚡ 5-Minute Setup

### Prerequisites
- Docker & Docker Compose installed
- curl (for testing)
- bash

### Step 1: Clone & Navigate
```bash
git clone https://github.com/yourusername/mcp-policy-orch.git
cd mcp-policy-orch
```

### Step 2: Start Services
```bash
docker-compose up --build
```

**Wait 15-20 seconds** for initialization.

### Step 3: Verify
```bash
# In new terminal:
curl http://localhost:3000/health

# Expected: {"status":"healthy",...}
```

### Step 4: Run Tests
```bash
chmod +x test_system.sh
./test_system.sh

# Expected: ✅ ALL TESTS PASSED!
```

**Done!** 🎉 System is running.

---

## 🎯 First Analysis

### Analyze Text with PII
```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Max Mueller, max@example.de, SSN: 123-45-6789"}'
```

**Response includes:**
- ✅ PII detected (email, SSN)
- ✅ Risk score: 60 (HIGH_RISK)
- ✅ GDPR violations
- ✅ Required safeguards

### Response Breakdown

```json
{
  "summary": {
    "overall_assessment": "🔴 HIGH_RISK - Immediate review required",
    "risk_score": 60
  },
  "analysis": {
    "data_guard": {
      "sensitivity_level": "confidential",
      "pii_types": ["email", "ssn"]
    },
    "risk_agent": {
      "risk_score": 60,
      "category": "high_risk"
    },
    "compliance_agent": {
      "violations": [
        "Article 9: Identity data - explicit consent required",
        "Article 32: SSN requires strong encryption"
      ]
    }
  }
}
```

---

## 📊 Try Different Inputs

### Low Risk (Email Only)
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "Contact info@example.com"}'
# Result: 🟢 MINIMAL_RISK
```

### Medium Risk
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "John Smith john.smith@company.com"}'
# Result: 🟡 LOW_RISK
```

### High Risk (Multiple PII)
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "Credit card 4532-1234-5678-9010 SSN 123-45-6789"}'
# Result: 🔴 HIGH_RISK
```

### Compliance Issues
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "Patient medical records: AIDS diagnosis"}'
# Result: Article 9 (Special Categories) violation
```

---

## 🔍 Check Agent Status

### List Agents
```bash
curl http://localhost:3000/agents | jq '.'

# Shows all 4 agents registered:
# - data-guard-agent
# - risk-agent
# - compliance-agent
# - research-agent
```

### Check Metrics
```bash
curl http://localhost:3000/metrics

# Shows:
# mcp_agents_registered 4
```

---

## 📊 View Dashboards

### Grafana (Visualization)
```bash
# Open browser
open http://localhost:3001

# Login: admin / admin

# View real-time dashboards
```

### Prometheus (Metrics)
```bash
# Open browser
open http://localhost:9090

# Explore metrics
# Try: mcp_agents_registered
```

---

## 🧪 Run Full Test Suite

```bash
./test_system.sh
```

**Tests cover:**
1. ✅ Infrastructure Health (OPA, Redis, Prometheus)
2. ✅ Text Analysis (Low, Medium, High Risk)
3. ✅ Error Handling (Invalid JSON, Missing fields)
4. ✅ API Endpoints (health, analyze, agents)

**Expected output:**
```
========================================
✅ ALL TESTS PASSED!
========================================
Tests Passed: 12
Tests Failed: 0
Pass Rate: 100%
```

---

## 🛑 Stop & Restart

### Stop Services
```bash
docker-compose down
```

### Restart
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f mcp-control-plane
```

---

## 📚 Next Steps

1. **Read full documentation:**
   - `docs/README.md` - System overview
   - `docs/API.md` - REST API reference
   - `docs/AGENTS.md` - Agent descriptions

2. **Try API endpoints:**
   - `POST /analyze` - Main feature
   - `GET /agents` - List agents
   - `POST /policies/evaluate` - Policy testing

3. **Explore policies:**
   - `control-plane/policies/agent_control.rego`
   - `control-plane/policies/data_governance.rego`
   - `control-plane/policies/eu_ai_act.rego`

4. **Monitor system:**
   - Grafana dashboard: http://localhost:3001
   - Prometheus: http://localhost:9090
   - Control Plane logs: `docker logs mcp-control-plane`

---

## 🔧 Common Commands

### Check Status
```bash
# All containers
docker ps

# Specific service
docker ps | grep control-plane

# Health check
curl http://localhost:3000/health
```

### View Logs
```bash
# All services
docker-compose logs

# Follow Control Plane
docker-compose logs -f mcp-control-plane

# Last 50 lines
docker-compose logs --tail=50
```

### Rebuild Services
```bash
# Rebuild one service
docker-compose up -d --build mcp-control-plane

# Rebuild all
docker-compose build --no-cache
docker-compose up -d
```

### Reset Everything
```bash
# Remove all containers & volumes
docker-compose down -v

# Rebuild from scratch
docker-compose build --no-cache
docker-compose up -d

# Run tests
./test_system.sh
```

---

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Free port 3000
lsof -i :3000
kill -9 <PID>
```

### OPA Not Starting
```bash
# Check logs
docker logs mcp-opa-server

# Restart
docker-compose restart mcp-opa-server

# Check policy files
ls -la control-plane/policies/
```

### Agents Not Registering
```bash
# Check Control Plane logs
docker logs mcp-control-plane

# Restart all
docker-compose restart
```

### Test Suite Failing
```bash
# Check service status
docker ps

# Make sure all services are "Up"
# If not, wait 20 seconds and retry
./test_system.sh
```

---

## 📖 Documentation Files

| File | Purpose |
|------|---------|
| **README.md** | System overview & features |
| **ARCHITECTURE.md** | System architecture details |
| **API.md** | REST API reference |
| **AGENTS.md** | Agent descriptions |
| **POLICIES.md** | Rego policy documentation |
| **OPA_INTEGRATION.md** | OPA integration details |
| **USAGE.md** | Detailed usage examples |
| **INSTALLATION_GUIDE.md** | Complete installation |
| **QUICKSTART.md** | This file - quick setup |

---

## 🚀 Ready to Go!

You now have:
- ✅ OPA-based policy engine
- ✅ Intelligent text analysis
- ✅ PII detection
- ✅ Risk assessment
- ✅ GDPR compliance checking
- ✅ Real-time monitoring
- ✅ Full test coverage

**Start analyzing text with:**
```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here"}'
```

---

**Quick Start Version:** 1.0  
**Last Updated:** December 13, 2025  
**Status:** ✅ Ready to Use
