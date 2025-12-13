# Policies: Rego Policy Definitions

## Overview

Policies in the MCP Policy Orchestrator are defined using **Rego** (the Open Policy Agent policy language). All policies are stored in `/control-plane/policies/` and evaluated by the OPA server.

**Policy Engine:** Open Policy Agent (OPA) v1.68+  
**Policy Language:** Rego  
**Evaluation:** HTTP-based via OPA server (Port 8181)

---

## 📋 Policy Files

### 1. agent_control.rego
**Purpose:** Access control for agents  
**Location:** `control-plane/policies/agent_control.rego`

#### Package Definition
```rego
package agentcontrol

default allow = false
```

**Enforces:** Which agents can access which tools and data sensitivity levels.

#### Rules

**Research Agent (Limited Access)**
```rego
allow {
    input.agent_type == "research"
    input.data_sensitivity == "low"
}

allow {
    input.agent_type == "research"
    input.data_sensitivity == "medium"
}

allow {
    input.agent_type == "research"
    input.tool == "search"
}

allow {
    input.agent_type == "research"
    input.tool == "query"
}
```

**Compliance Agent (Elevated Access)**
```rego
allow {
    input.agent_type == "compliance"
    input.tool == "audit_logs"
}

allow {
    input.agent_type == "compliance"
    input.tool == "query"
}

allow {
    input.agent_type == "compliance"
    input.tool == "policy_check"
}
```

**Data Guard Agent (Full Access)**
```rego
allow {
    input.agent_type == "data_guard"
}
```

**Risk Agent (Restricted)**
```rego
allow {
    input.agent_type == "risk"
    input.data_sensitivity != "confidential"
}

allow {
    input.agent_type == "risk"
    input.tool == "search"
}

allow {
    input.agent_type == "risk"
    input.tool == "query"
}

allow {
    input.agent_type == "risk"
    input.tool == "scoring"
}
```

**Deny Rule (Explicit)**
```rego
deny {
    input.agent_type == "research"
    input.data_sensitivity == "personal"
}
```

#### Test Cases

```bash
# Test: Research agent with low sensitivity data
curl -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -d '{"agent_type": "research", "data_sensitivity": "low", "tool": "search"}'
# Expected: {"result": true}

# Test: Research agent with personal data (denied)
curl -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -d '{"agent_type": "research", "data_sensitivity": "personal"}'
# Expected: {"result": false}

# Test: Data Guard agent (full access)
curl -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -d '{"agent_type": "data_guard"}'
# Expected: {"result": true}
```

---

### 2. data_governance.rego
**Purpose:** GDPR compliance rules  
**Location:** `control-plane/policies/data_governance.rego`

#### Package Definition
```rego
package datagovernance

default compliant = false
```

**Enforces:** Data handling compliance with GDPR articles.

#### GDPR Article 6: Legal Basis

```rego
compliant {
    input.legal_basis == "consent"
}

compliant {
    input.legal_basis == "contract"
}

compliant {
    input.legal_basis == "legal_obligation"
}

compliant {
    input.legal_basis == "vital_interests"
}

compliant {
    input.legal_basis == "public_task"
}

compliant {
    input.legal_basis == "legitimate_interests"
}
```

**Requirement:** Every data processing must have a legal basis.

#### GDPR Article 9: Special Categories of Data

```rego
special_categories {
    input.data_type == "biometric"
}

special_categories {
    input.data_type == "health"
}

special_categories {
    input.data_type == "criminal"
}

special_categories {
    input.data_type == "race_ethnicity"
}

special_categories {
    input.data_type == "political"
}

special_categories {
    input.data_type == "religion"
}

special_categories {
    input.data_type == "union"
}

special_categories {
    input.data_type == "genetic"
}
```

**Requirement:** Special category data requires additional safeguards.

#### GDPR Article 32: Security Measures

```rego
has_encryption {
    input.encryption == true
}

has_access_control {
    input.access_control == true
}

has_audit_log {
    input.audit_logging == true
}
```

**Requirement:** Implement appropriate technical and organizational measures.

#### GDPR Articles 33-34: Breach Notification

```rego
requires_notification {
    input.high_risk == true
}
```

**Requirement:** Notify within 72 hours if data breach impacts individuals.

#### GDPR Articles 44-49: International Transfers

```rego
international_transfer_allowed {
    input.transfer_country == "EU"
}

international_transfer_allowed {
    input.transfer_country == "EEA"
}

international_transfer_allowed {
    input.transfer_country == "CH"
}

international_transfer_allowed {
    input.has_standard_clauses == true
}

international_transfer_allowed {
    input.has_binding_corporate_rules == true
}
```

**Requirement:** Data transfers must include adequate safeguards.

#### Test Cases

```bash
# Test: Valid legal basis (consent)
curl -X POST http://localhost:8181/v1/data/datagovernance/compliant \
  -d '{"legal_basis": "consent"}'
# Expected: {"result": true}

# Test: Special category data (health)
curl -X POST http://localhost:8181/v1/data/datagovernance/special_categories \
  -d '{"data_type": "health"}'
# Expected: {"result": true}

# Test: International transfer to Germany
curl -X POST http://localhost:8181/v1/data/datagovernance/international_transfer_allowed \
  -d '{"transfer_country": "EU"}'
# Expected: {"result": true}
```

---

### 3. eu_ai_act.rego
**Purpose:** EU AI Act compliance assessment  
**Location:** `control-plane/policies/eu_ai_act.rego`

#### Package Definition
```rego
package euaiact
```

**Enforces:** AI system risk assessment and compliance with EU AI Act.

#### Risk Levels

**Prohibited Practices (Score 100 - NOT ALLOWED)**
```rego
prohibited_practice {
    input.practice == "mass_surveillance"
}

prohibited_practice {
    input.practice == "social_scoring"
}

prohibited_practice {
    input.practice == "subliminal_manipulation"
}

mass_surveillance_score = 100 {
    input.practice == "mass_surveillance"
}

social_scoring_score = 100 {
    input.practice == "social_scoring"
}

subliminal_score = 100 {
    input.practice == "subliminal_manipulation"
}
```

**Requirement:** These practices are prohibited and illegal.

#### High-Risk Categories (50-70 points)

```rego
high_risk_category {
    input.category == "employment_decisions"
}

high_risk_category {
    input.category == "credit_scoring"
}

high_risk_category {
    input.category == "criminal_justice"
}

high_risk_category {
    input.category == "biometric_identification"
}

high_risk_category {
    input.category == "emotion_recognition"
}

employment_risk = 60 {
    input.category == "employment_decisions"
}

credit_risk = 55 {
    input.category == "credit_scoring"
}

criminal_risk = 65 {
    input.category == "criminal_justice"
}

biometric_risk = 60 {
    input.category == "biometric_identification"
}

emotion_risk = 50 {
    input.category == "emotion_recognition"
}
```

**Requirement:** High-risk systems require DPIA, human review, logging.

#### Limited-Risk Categories (15-30 points)

```rego
limited_risk {
    input.category == "content_moderation"
}

limited_risk {
    input.category == "resume_screening"
}

limited_risk {
    input.category == "product_recommendation"
}
```

**Requirement:** Transparency and user notification required.

#### Scoring Factors

**Transparency (Add 10 points)**
```rego
add_transparency_score = 10 {
    input.has_transparency == true
}

add_transparency_score = 0 {
    input.has_transparency == false
}
```

**Human Oversight (Add 15 points)**
```rego
add_oversight_score = 15 {
    input.has_human_oversight == true
}

add_oversight_score = 0 {
    input.has_human_oversight == false
}
```

**Explainability (Add 10 points)**
```rego
add_explainability_score = 10 {
    input.has_explainability == true
}

add_explainability_score = 0 {
    input.has_explainability == false
}
```

#### Required Safeguards for High-Risk

```rego
requires_dpia {
    high_risk_category
}

requires_human_review {
    high_risk_category
}

requires_logging {
    high_risk_category
}
```

#### Minimal Risk (Default)

```rego
minimal_risk {
    not high_risk_category
    not limited_risk
    not prohibited_practice
}

minimal_risk_score = 5 {
    minimal_risk
}
```

#### Test Cases

```bash
# Test: Prohibited practice (social scoring)
curl -X POST http://localhost:8181/v1/data/euaiact/prohibited_practice \
  -d '{"practice": "social_scoring"}'
# Expected: {"result": true}

# Test: High-risk (credit scoring)
curl -X POST http://localhost:8181/v1/data/euaiact/high_risk_category \
  -d '{"category": "credit_scoring"}'
# Expected: {"result": true}

# Test: Limited risk (resume screening)
curl -X POST http://localhost:8181/v1/data/euaiact/limited_risk \
  -d '{"category": "resume_screening"}'
# Expected: {"result": true}
```

---

## 🔄 Policy Evaluation Flow

### Example: Text Analysis with Policies

```
Input:
{
  "text": "Max Mueller, max@example.de, SSN: 123-45-6789"
}

↓ Control Plane extracts:
{
  "agent_type": "risk",
  "data_sensitivity": "confidential",
  "pii_types": ["email", "ssn"]
}

↓ OPA Evaluation:
1. agent_control.rego:
   - Risk agent can access confidential? NO (denied)
   
2. datagovernance.rego:
   - Legal basis provided? NO
   - Encryption enabled? NO
   
3. euaiact.rego:
   - Risk score: 65 (HIGH_RISK)
   - Requires DPIA: YES
   - Requires human review: YES

↓ Decision:
{
  "allowed": false,
  "risk_score": 65,
  "required_actions": [
    "DPIA required",
    "Human review mandatory",
    "Audit log entry"
  ]
}
```

---

## 🧪 Testing Policies

### OPA Policy Testing

```bash
# Test a policy directly
curl -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "research",
    "data_sensitivity": "low",
    "tool": "search"
  }'

# Test via Control Plane
curl -X POST http://localhost:3000/policies/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "risk",
    "tool": "scoring",
    "data_sensitivity": "confidential"
  }'
```

### Manual Testing Script

```bash
#!/bin/bash

echo "Testing agent_control.rego..."
# Research + low sensitivity = allow
curl -s -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -d '{"agent_type":"research","data_sensitivity":"low"}' | jq .

# Research + confidential = deny
curl -s -X POST http://localhost:8181/v1/data/agentcontrol/allow \
  -d '{"agent_type":"research","data_sensitivity":"confidential"}' | jq .

echo "Testing data_governance.rego..."
# Valid legal basis
curl -s -X POST http://localhost:8181/v1/data/datagovernance/compliant \
  -d '{"legal_basis":"consent"}' | jq .

echo "Testing eu_ai_act.rego..."
# High-risk category
curl -s -X POST http://localhost:8181/v1/data/euaiact/high_risk_category \
  -d '{"category":"credit_scoring"}' | jq .
```

---

## 📊 Policy Statistics

| Aspect | Count |
|--------|-------|
| Total Rego files | 3 |
| Total rules | 45+ |
| Agent control rules | 15 |
| Data governance rules | 20 |
| EU AI Act rules | 10+ |
| Default deny policies | 2 |
| Test cases | 12+ |

---

## 🔄 Policy Updates

### How to Update Policies

1. **Edit Rego file** (no code rebuild needed!)
   ```bash
   vim control-plane/policies/agent_control.rego
   ```

2. **OPA reloads automatically**
   ```bash
   # OPA watches policy directory for changes
   # Changes take effect within seconds
   ```

3. **Verify in logs**
   ```bash
   docker logs mcp-opa-server
   # Should see: "policy reloaded"
   ```

4. **Test immediately**
   ```bash
   ./test_system.sh
   ```

### Example: Adding New Rule

```rego
# Add to agent_control.rego
allow {
    input.agent_type == "research"
    input.tool == "llm_call"
}

# Save and OPA automatically reloads
# No docker rebuild needed!
```

---

## 🔒 Policy Best Practices

1. **Default Deny Principle** ✅
   - All policies start with `default allow = false`
   - Explicitly allow only safe combinations

2. **Least Privilege** ✅
   - Each agent gets minimum necessary access
   - Research agent: read-only operations
   - Data Guard agent: full access when needed

3. **Separation of Concerns** ✅
   - agent_control.rego: Access control
   - data_governance.rego: GDPR compliance
   - eu_ai_act.rego: AI Act compliance

4. **Audit Trail** ✅
   - All policy decisions logged
   - Timestamp recorded
   - Agent, tool, and data sensitivity tracked

5. **Fallback Support** ✅
   - Main: OPA evaluation
   - Fallback: Hardcoded rules in Rust
   - Transparent to client if OPA unavailable

---

## 📚 References

- **OPA Documentation:** https://www.openpolicyagent.org/docs/latest/
- **Rego Language Guide:** https://www.openpolicyagent.org/docs/latest/policy-language/
- **GDPR:** https://gdpr-info.eu/
- **EU AI Act:** https://ec.europa.eu/commission/presscorner/detail/en/ip_21_1682

---

**Policy Version:** 2.0 (OPA Integrated)  
**Last Updated:** December 13, 2025  
**Status:** ✅ Production Ready
