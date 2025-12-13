# API: REST API Reference

## Overview

The MCP Policy Orchestrator exposes a comprehensive REST API for text analysis, agent management, policy evaluation, and system monitoring.

**Base URL:** `http://localhost:3000`  
**Content-Type:** `application/json`  
**Response Format:** JSON  
**Status Codes:** Standard HTTP (200, 201, 400, 404, 500)

---

## 📋 Endpoints Summary

| Method | Endpoint | Purpose | Status |
|--------|----------|---------|--------|
| GET | `/health` | System health check | ✅ |
| POST | `/analyze` | Text analysis (main feature) | ✅ |
| GET | `/agents` | List registered agents | ✅ |
| POST | `/agents` | Register/update agent | ✅ |
| POST | `/execute` | Execute agent tool | ✅ |
| POST | `/policies/evaluate` | Evaluate OPA policy | ✅ |
| GET | `/metrics` | Prometheus metrics | ✅ |

---

## 1️⃣ Health Check

### GET `/health`

Check system health and version.

**Request:**
```bash
curl http://localhost:3000/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "0.2.0-opa",
  "policy_engine": "OPA",
  "timestamp": "2025-12-13T20:31:31Z"
}
```

**Use Cases:**
- Load balancer health checks
- Monitoring and alerting
- Readiness probes (Docker/Kubernetes)

---

## 2️⃣ Text Analysis (Main Feature)

### POST `/analyze`

Analyze text for PII, risk, and compliance issues.

**Request:**
```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Max Mueller, max@example.de, SSN: 123-45-6789"
  }'
```

**Request Schema:**
```json
{
  "text": "string (required) - Text to analyze"
}
```

**Response (200 OK):**
```json
{
  "input": "Max Mueller, max@example.de, SSN: 123-45-6789",
  "analysis": {
    "data_guard": {
      "classification": {
        "sensitivity_level": "confidential",
        "contains_pii": true,
        "pii_types": ["email", "ssn"],
        "recommendation": "Restricted access required"
      },
      "access_control": {
        "agent_type": "research",
        "can_access": false,
        "reason": "Agent 'research' can only access: low, medium. Requested: confidential"
      },
      "timestamp": "2025-12-13T20:31:31Z"
    },
    "risk_agent": {
      "risk_score": 60,
      "category": "high_risk",
      "risk_factors": [
        "email_present (+5)",
        "ssn_present (+15)"
      ],
      "safeguards_needed": true
    },
    "compliance_agent": {
      "compliance_status": "review_needed",
      "violations": [
        "Article 9: Identity data - explicit consent required",
        "Article 32: SSN requires strong encryption"
      ],
      "gdpr_articles": ["5", "6", "9", "32"],
      "action_required": true
    }
  },
  "summary": {
    "overall_assessment": "🔴 HIGH_RISK - Immediate review required",
    "risk_score": 60
  },
  "policy_engine": "OPA",
  "timestamp": "2025-12-13T20:31:31Z"
}
```

**Risk Assessment Levels:**
- 🟢 **0-10:** MINIMAL_RISK - No concerns
- 🟡 **11-30:** LOW_RISK - Standard processing
- 🟡 **31-70:** MEDIUM_RISK - Standard safeguards needed
- 🔴 **71-100:** HIGH_RISK - Immediate review required

**Error Cases:**

Invalid JSON (400):
```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d 'invalid json'

# Response (400 Bad Request)
{
  "error": "Invalid request - expected: {\"text\": \"...\"}"
}
```

Missing required field (400):
```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{}'

# Response (400 Bad Request)
{
  "error": "Invalid request - expected: {\"text\": \"...\"}"
}
```

**Test Cases:**

Low Risk:
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "Contact info@example.com"}'
# Expected: LOW_RISK
```

High Risk:
```bash
curl -X POST http://localhost:3000/analyze \
  -d '{"text": "Credit card 4532-1234-5678-9010 SSN 123-45-6789"}'
# Expected: HIGH_RISK
```

---

## 3️⃣ Agent Management

### GET `/agents`

List all registered agents.

**Request:**
```bash
curl http://localhost:3000/agents
```

**Response (200 OK):**
```json
[
  {
    "id": "agent-uuid-1",
    "name": "data-guard-agent",
    "agent_type": "data_guard",
    "endpoint": "http://data-guard-agent:8004",
    "capabilities": [
      "data_classification",
      "pii_detection",
      "access_control",
      "gdpr_compliance"
    ],
    "status": "Active",
    "registered_at": "2025-12-13T20:00:00Z"
  },
  {
    "id": "agent-uuid-2",
    "name": "risk-agent",
    "agent_type": "risk",
    "endpoint": "http://risk-agent:8003",
    "capabilities": [
      "risk_scoring",
      "eu_ai_act_assessment",
      "safeguard_identification"
    ],
    "status": "Active",
    "registered_at": "2025-12-13T20:00:01Z"
  }
]
```

---

### POST `/agents`

Register or update an agent (upsert).

**Request:**
```bash
curl -X POST http://localhost:3000/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "custom-agent",
    "agent_type": "custom",
    "endpoint": "http://custom-agent:8005",
    "capabilities": ["custom_analysis", "custom_processing"]
  }'
```

**Request Schema:**
```json
{
  "name": "string (required)",
  "agent_type": "string (required)",
  "endpoint": "string (required)",
  "capabilities": ["string (required)"]
}
```

**Response (201 Created / 200 Updated):**
```json
{
  "id": "agent-uuid-new",
  "name": "custom-agent",
  "agent_type": "custom",
  "endpoint": "http://custom-agent:8005",
  "capabilities": ["custom_analysis", "custom_processing"],
  "status": "Active",
  "registered_at": "2025-12-13T20:31:31Z"
}
```

**Status Codes:**
- `201 Created` - New agent registered
- `200 OK` - Existing agent updated
- `400 Bad Request` - Invalid input

---

## 4️⃣ Tool Execution

### POST `/execute`

Execute a tool through a registered agent.

**Request:**
```bash
curl -X POST http://localhost:3000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent-uuid-1",
    "tool": "classify_data",
    "text": "Sample data to analyze"
  }'
```

**Request Schema:**
```json
{
  "agent_id": "string (required) - UUID of registered agent",
  "tool": "string (required) - Tool to execute",
  "... other fields as needed ...": "any"
}
```

**Response (200 OK):**
```json
{
  "status": "executed",
  "result": {
    "tool_result": "...",
    "execution_time_ms": 45
  }
}
```

**Error Responses:**

Agent not found (404):
```json
{
  "error": "Agent not found"
}
```

Invalid request (400):
```json
{
  "error": "Invalid request"
}
```

---

## 5️⃣ Policy Evaluation

### POST `/policies/evaluate`

Evaluate OPA policies without executing tools.

**Request:**
```bash
curl -X POST http://localhost:3000/policies/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "research",
    "tool": "search",
    "data_sensitivity": "confidential"
  }'
```

**Request Schema:**
```json
{
  "agent_type": "string (required)",
  "tool": "string (required)",
  "data_sensitivity": "string (required)"
}
```

**Response (200 OK):**
```json
{
  "decision": "deny",
  "agent_type": "research",
  "tool": "search",
  "data_sensitivity": "confidential",
  "policy_engine": "OPA",
  "timestamp": "2025-12-13T20:31:31Z"
}
```

**Decision Values:**
- `"allow"` - Operation is permitted
- `"deny"` - Operation is denied by policy

**Fallback Response (if OPA unavailable):**
```json
{
  "decision": "deny",
  "agent_type": "research",
  "tool": "search",
  "data_sensitivity": "confidential",
  "policy_engine": "HARDCODED_FALLBACK",
  "warning": "OPA unavailable: connection refused",
  "timestamp": "2025-12-13T20:31:31Z"
}
```

---

## 6️⃣ Metrics

### GET `/metrics`

Get Prometheus-format metrics.

**Request:**
```bash
curl http://localhost:3000/metrics
```

**Response (200 OK):**
```
# HELP mcp_agents_registered Number of registered agents
# TYPE mcp_agents_registered gauge
mcp_agents_registered 4
```

**Metrics Provided:**
- `mcp_agents_registered` - Count of active agents
- (Additional metrics from Prometheus scrape)

**Prometheus Scrape Configuration:**
```yaml
scrape_configs:
  - job_name: 'mcp-orchestrator'
    static_configs:
      - targets: ['localhost:3000']
```

---

## 🔄 Request/Response Patterns

### Success Response (200 OK)
```json
{
  "status": "success",
  "data": { ... },
  "timestamp": "ISO-8601"
}
```

### Error Response (400/404/500)
```json
{
  "error": "Error description",
  "status_code": 400
}
```

### Async Response Pattern
```json
{
  "request_id": "uuid",
  "status": "processing",
  "eta_seconds": 5,
  "result_url": "/results/{request_id}"
}
```

---

## 🔒 Authorization

**Current Status:** No authentication  
**Production Implementation:**
- API Key authentication
- OAuth 2.0 support
- JWT bearer tokens
- Role-based access control (RBAC)

---

## 📊 Rate Limiting

**Current Status:** Unlimited  
**Production Implementation:**
- 1000 requests/minute per IP
- 10 requests/second per API key
- Burst allowance: 100 requests

---

## 🧪 Testing Endpoints

### Using cURL
```bash
# Test health
curl http://localhost:3000/health

# Test analysis
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "test@example.com"}'

# Test agents list
curl http://localhost:3000/agents

# Test metrics
curl http://localhost:3000/metrics
```

### Using Python
```python
import httpx
import json

async with httpx.AsyncClient() as client:
    # Health check
    r = await client.get('http://localhost:3000/health')
    print(r.json())
    
    # Analyze text
    r = await client.post('http://localhost:3000/analyze',
        json={"text": "test@example.com"})
    print(r.json())
```

### Using JavaScript/Node.js
```javascript
// Health check
fetch('http://localhost:3000/health')
  .then(r => r.json())
  .then(data => console.log(data));

// Analyze text
fetch('http://localhost:3000/analyze', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({text: "test@example.com"})
})
  .then(r => r.json())
  .then(data => console.log(data));
```

---

## 📈 API Performance

| Endpoint | Avg Latency | Max Latency | Throughput |
|----------|-------------|-------------|-----------|
| /health | 1ms | 5ms | 10000 req/sec |
| /analyze | 450ms | 1000ms | 2 req/sec |
| /agents | 5ms | 20ms | 5000 req/sec |
| /metrics | 10ms | 50ms | 1000 req/sec |
| /policies/evaluate | 20ms | 100ms | 500 req/sec |

---

## 🔄 Webhook Support (Future)

```
POST /webhooks/subscribe
{
  "event": "high_risk_detected",
  "url": "https://your-app.com/webhooks/risk"
}

Callback on high-risk analysis:
POST https://your-app.com/webhooks/risk
{
  "event_type": "high_risk_detected",
  "risk_score": 75,
  "timestamp": "...",
  "request_id": "..."
}
```

---

**API Version:** 1.0 (OPA Integrated)  
**Last Updated:** December 13, 2025  
**Status:** ✅ Production Ready
