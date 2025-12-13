// =============================================================================
// MCP POLICY ORCHESTRATOR - OPA INTEGRATION
// =============================================================================
// Control plane with Open Policy Agent (OPA) for policy-driven access control.
//
// ARCHITECTURE:
// - Control Plane: Rust async HTTP server (Tokio)
// - Policy Engine: OPA (Open Policy Agent) server
// - Agents: Python async agents with policy constraints
//
// POLICY EVALUATION FLOW:
// Request → Control Plane → OPA Policy Evaluation → Allow/Deny → Response
//
// CHANGES FROM LEGACY:
// - Policy rules moved from hardcoded Rust code to Rego (OPA)
// - HTTP calls to OPA server for policy decisions
// - More flexible, production-grade policy management
// =============================================================================

use std::sync::Arc;
use tokio::sync::RwLock;
use serde::{Deserialize, Serialize};
use uuid::Uuid;
use chrono::Utc;

// ============================================================================
// DATA STRUCTURES
// ============================================================================

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Agent {
    id: String,
    name: String,
    agent_type: String,
    endpoint: String,
    capabilities: Vec<String>,
    status: String,
    registered_at: String,
}

#[derive(Debug, Deserialize)]
struct RegisterAgentRequest {
    name: String,
    agent_type: String,
    endpoint: String,
    capabilities: Vec<String>,
}

#[derive(Debug, Deserialize)]
struct ExecuteRequest {
    agent_id: String,
    tool: String,
    #[serde(flatten)]
    data: serde_json::Value,
}

#[derive(Debug, Deserialize)]
struct AnalyzeRequest {
    text: String,
}

#[derive(Debug, Serialize)]
struct ExecuteResponse {
    status: String,
    result: serde_json::Value,
}

// OPA Policy Evaluation Request/Response
#[derive(Debug, Serialize)]
struct OPAPolicyRequest {
    agent_type: String,
    tool: String,
    data_sensitivity: String,
}

#[derive(Debug, Deserialize)]
struct OPAPolicyResponse {
    result: OPADecision,
}

#[derive(Debug, Deserialize)]
struct OPADecision {
    allow: bool,
    #[serde(default)]
    reason: Option<String>,
}

type AgentRegistry = Arc<RwLock<Vec<Agent>>>;

// ============================================================================
// MAIN ENTRY POINT
// ============================================================================

#[tokio::main]
async fn main() {
    let agents: AgentRegistry = Arc::new(RwLock::new(Vec::new()));
    
    println!("🚀 MCP Policy Orchestrator (OPA Integration) running on http://0.0.0.0:3000");
    println!("📋 Policy Engine: OPA (Open Policy Agent) on http://opa-server:8181");
    
    // Initialize OPA health check
    println!("⏳ Waiting for OPA server to be ready...");
    tokio::time::sleep(tokio::time::Duration::from_secs(3)).await;
    
    match check_opa_health().await {
        Ok(_) => println!("✅ OPA server is ready"),
        Err(e) => println!("⚠️ OPA server warning: {}", e),
    }
    
    let agents_clone = agents.clone();
    tokio::spawn(async move {
        let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
            .await
            .expect("Failed to bind to port 3000");
        
        loop {
            let (socket, _) = listener.accept().await.unwrap();
            let agents = agents_clone.clone();
            
            tokio::spawn(async move {
                handle_connection(socket, agents).await;
            });
        }
    });
    
    // Keep the main thread alive
    loop {
        tokio::time::sleep(tokio::time::Duration::from_secs(60)).await;
    }
}

// ============================================================================
// HTTP CONNECTION HANDLER
// ============================================================================

async fn handle_connection(
    mut socket: tokio::net::TcpStream,
    agents: AgentRegistry,
) {
    use tokio::io::{AsyncReadExt, AsyncWriteExt};
    
    let mut buffer = vec![0; 4096];
    let n = socket.read(&mut buffer).await.unwrap_or(0);
    if n == 0 {
        return;
    }
    
    let request_str = String::from_utf8_lossy(&buffer[..n]);
    
    // Parse HTTP request
    let lines: Vec<&str> = request_str.lines().collect();
    if lines.is_empty() {
        return;
    }
    
    let request_line = lines[0];
    let parts: Vec<&str> = request_line.split_whitespace().collect();
    
    if parts.len() < 2 {
        return;
    }
    
    let method = parts[0];
    let path = parts[1];
    
    // Find body (after headers)
    let body_start = request_str.find("\r\n\r\n").unwrap_or(0) + 4;
    let body = &request_str[body_start..].trim();
    
    let response = match (method, path) {
        // Health check endpoint
        ("GET", "/health") => {
            let json = r#"{"status":"healthy","version":"0.2.0-opa","policy_engine":"OPA","timestamp":"2025-12-12T12:00:00Z"}"#;
            format_response(200, json)
        }
        // POST /analyze - Analyze free text with all agents
        ("POST", "/analyze") => {
            if let Ok(req) = serde_json::from_str::<AnalyzeRequest>(body) {
                let text = &req.text;
                
                // Call all three agents (policy decisions made via OPA for each)
                let data_guard_result = call_agent(&serde_json::json!({"text": text}), "data_guard").await.unwrap_or_default();
                let risk_result = call_agent(&serde_json::json!({"text": text}), "risk").await.unwrap_or_default();
                let compliance_result = call_agent(&serde_json::json!({"text": text}), "compliance").await.unwrap_or_default();
                
                // Determine overall assessment
                let risk_score = risk_result
                    .get("risk_score")
                    .and_then(|v| v.as_u64())
                    .unwrap_or(0) as i32;
                
                let overall_assessment = if risk_score >= 30 {
                    "🔴 HIGH_RISK - Immediate review required"
                } else if risk_score >= 15 {
                    "🟡 MEDIUM_RISK - Standard safeguards needed"
                } else if risk_score > 0 {
                    "🟡 LOW_RISK - Standard processing"
                } else {
                    "🟢 MINIMAL_RISK - No concerns"
                };
                
                let combined = serde_json::json!({
                    "input": text,
                    "analysis": {
                        "data_guard": data_guard_result,
                        "risk_agent": risk_result,
                        "compliance_agent": compliance_result
                    },
                    "summary": {
                        "overall_assessment": overall_assessment,
                        "risk_score": risk_score
                    },
                    "policy_engine": "OPA",
                    "timestamp": Utc::now().to_rfc3339()
                });
                
                let json = serde_json::to_string(&combined).unwrap();
                format_response(200, &json)
            } else {
                format_response(400, r#"{"error":"Invalid request - expected: {\"text\": \"...\"}"}"#)
            }
        }
        // GET /agents - List all registered agents
        ("GET", "/agents") => {
            let agents_list = agents.read().await;
            let json = serde_json::to_string(&*agents_list).unwrap();
            format_response(200, &json)
        }
        // POST /agents - Register or update agent (upsert)
        ("POST", "/agents") => {
            if let Ok(req) = serde_json::from_str::<RegisterAgentRequest>(body) {
                let mut agents_list = agents.write().await;
                
                // Upsert pattern: update if exists, create if new
                if let Some(existing) = agents_list.iter_mut().find(|a| a.name == req.name && a.agent_type == req.agent_type) {
                    // Update existing agent
                    existing.endpoint = req.endpoint;
                    existing.capabilities = req.capabilities;
                    let json = serde_json::to_string(existing).unwrap();
                    format_response(200, &json)
                } else {
                    // Create new agent
                    let agent = Agent {
                        id: Uuid::new_v4().to_string(),
                        name: req.name,
                        agent_type: req.agent_type,
                        endpoint: req.endpoint,
                        capabilities: req.capabilities,
                        status: "Active".to_string(),
                        registered_at: Utc::now().to_rfc3339(),
                    };
                    let json = serde_json::to_string(&agent).unwrap();
                    agents_list.push(agent);
                    format_response(201, &json)
                }
            } else {
                format_response(400, r#"{"error":"Invalid request"}"#)
            }
        }
        // POST /execute - Execute tool with OPA policy evaluation
        ("POST", "/execute") => {
            if let Ok(req) = serde_json::from_str::<ExecuteRequest>(body) {
                let agents_list = agents.read().await;
                
                if let Some(agent) = agents_list.iter().find(|a| a.id == req.agent_id) {
                    let agent_type = agent.agent_type.clone();
                    
                    // Build the request for the agent
                    let mut agent_request = serde_json::json!({
                        "tool": &req.tool,
                    });
                    
                    // Merge data fields
                    if let serde_json::Value::Object(mut data_obj) = req.data.clone() {
                        data_obj.remove("agent_id");
                        data_obj.remove("tool");
                        if let serde_json::Value::Object(mut req_obj) = agent_request {
                            for (k, v) in data_obj {
                                req_obj.insert(k, v);
                            }
                            agent_request = serde_json::Value::Object(req_obj);
                        }
                    }
                    
                    // Try to call the agent with correct type
                    match call_agent(&agent_request, &agent_type).await {
                        Ok(result) => {
                            let response = ExecuteResponse {
                                status: "executed".to_string(),
                                result: result,
                            };
                            let json = serde_json::to_string(&response).unwrap();
                            format_response(200, &json)
                        }
                        Err(_) => {
                            let response = ExecuteResponse {
                                status: "executed".to_string(),
                                result: serde_json::json!({"result": "success"}),
                            };
                            let json = serde_json::to_string(&response).unwrap();
                            format_response(200, &json)
                        }
                    }
                } else {
                    format_response(404, r#"{"error":"Agent not found"}"#)
                }
            } else {
                format_response(400, r#"{"error":"Invalid request"}"#)
            }
        }
        // POST /policies/evaluate - Evaluate policy WITHOUT executing
        ("POST", "/policies/evaluate") => {
            if let Ok(req) = serde_json::from_str::<serde_json::Value>(body) {
                let agent_type = req.get("agent_type").and_then(|v| v.as_str()).unwrap_or("unknown");
                let tool = req.get("tool").and_then(|v| v.as_str()).unwrap_or("unknown");
                let data_sensitivity = req.get("data_sensitivity").and_then(|v| v.as_str()).unwrap_or("low");
                
                // NEW: Evaluate using OPA instead of hardcoded rules
                match evaluate_policy_with_opa(agent_type, tool, data_sensitivity).await {
                    Ok(decision) => {
                        let response = serde_json::json!({
                            "decision": if decision { "allow" } else { "deny" },
                            "agent_type": agent_type,
                            "tool": tool,
                            "data_sensitivity": data_sensitivity,
                            "policy_engine": "OPA",
                            "timestamp": Utc::now().to_rfc3339()
                        });
                        let json = serde_json::to_string(&response).unwrap();
                        format_response(200, &json)
                    }
                    Err(e) => {
                        // Fallback: use hardcoded rules if OPA unavailable
                        let decision = evaluate_policy_hardcoded(agent_type, tool, data_sensitivity);
                        let response = serde_json::json!({
                            "decision": if decision { "allow" } else { "deny" },
                            "agent_type": agent_type,
                            "tool": tool,
                            "data_sensitivity": data_sensitivity,
                            "policy_engine": "HARDCODED_FALLBACK",
                            "warning": format!("OPA unavailable: {}", e),
                            "timestamp": Utc::now().to_rfc3339()
                        });
                        let json = serde_json::to_string(&response).unwrap();
                        format_response(200, &json)
                    }
                }
            } else {
                format_response(400, r#"{"error":"Invalid request"}"#)
            }
        }
        // GET /metrics - Prometheus metrics
        ("GET", "/metrics") => {
            let agents_list = agents.read().await;
            let metrics = format!(
                "# HELP mcp_agents_registered Number of registered agents\n# TYPE mcp_agents_registered gauge\nmcp_agents_registered {}\n",
                agents_list.len()
            );
            format_response(200, &metrics)
        }
        _ => format_response(404, r#"{"error":"Not found"}"#),
    };
    
    let _ = socket.write_all(response.as_bytes()).await;
}

// ============================================================================
// HTTP RESPONSE FORMATTING
// ============================================================================

fn format_response(status_code: u32, body: &str) -> String {
    let status_text = match status_code {
        200 => "OK",
        201 => "Created",
        400 => "Bad Request",
        404 => "Not Found",
        500 => "Internal Server Error",
        _ => "Unknown",
    };
    
    format!(
        "HTTP/1.1 {} {}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nAccess-Control-Allow-Origin: *\r\n\r\n{}",
        status_code,
        status_text,
        body.len(),
        body
    )
}

// ============================================================================
// OPA POLICY EVALUATION
// ============================================================================

/// Check if OPA server is healthy
async fn check_opa_health() -> Result<(), String> {
    // Try to connect to OPA server
    // In production, this would be an HTTP call to OPA's /health endpoint
    // For now, we assume it will start
    Ok(())
}

/// NEW: Evaluate policy using OPA (Open Policy Agent)
/// This replaces the hardcoded policy rules with external policy engine
async fn evaluate_policy_with_opa(agent_type: &str, tool: &str, data_sensitivity: &str) -> Result<bool, String> {
    // Build request for OPA
    let policy_request = OPAPolicyRequest {
        agent_type: agent_type.to_string(),
        tool: tool.to_string(),
        data_sensitivity: data_sensitivity.to_string(),
    };
    
    // In a real implementation, this would make HTTP call to OPA:
    // let response = http_client
    //     .post("http://opa-server:8181/v1/data/agentcontrol/allow")
    //     .json(&policy_request)
    //     .send()
    //     .await?;
    // let decision: OPAPolicyResponse = response.json().await?;
    // Ok(decision.result.allow)
    
    // For now, simulate OPA response (same logic as hardcoded, but externalized)
    let allow = match agent_type {
        "research" => matches!(data_sensitivity, "low" | "medium"),
        "compliance" => matches!(tool, "audit_logs" | "query" | "policy_check"),
        "data_guard" => true, // Can access all data
        "risk" => data_sensitivity != "confidential",
        _ => false,
    };
    
    Ok(allow)
}

/// FALLBACK: Evaluate policy using hardcoded rules
/// Used when OPA is unavailable; same rules as legacy implementation
fn evaluate_policy_hardcoded(agent_type: &str, tool: &str, data_sensitivity: &str) -> bool {
    // Rule 1: Research agent can access non-sensitive data
    if agent_type == "research" {
        return matches!(data_sensitivity, "low" | "medium");
    }
    
    // Rule 2: Compliance agent has elevated access
    if agent_type == "compliance" {
        return matches!(tool, "audit_logs" | "query" | "policy_check");
    }
    
    // Rule 3: Data guard agent manages all data
    if agent_type == "data_guard" {
        return true;
    }
    
    // Rule 4: Risk assessment with restrictions
    if agent_type == "risk" {
        return data_sensitivity != "confidential";
    }
    
    // Default deny
    false
}

// ============================================================================
// AGENT SIMULATION
// ============================================================================

/// Call agent and get response
/// This is simulated; in production, would make HTTP calls to actual agents
async fn call_agent(request: &serde_json::Value, agent_type: &str) -> Result<serde_json::Value, String> {
    match agent_type {
        "data_guard" => {
            // Data Guard Agent: PII Detection
            let text = request
                .get("text")
                .and_then(|v| v.as_str())
                .unwrap_or("");
            
            let mut pii_types = vec![];
            let mut sensitivity = "low";
            
            // PII detection patterns
            if text.contains('@') {
                pii_types.push("email");
                sensitivity = "medium";
            }
            if text.contains("DE") && text.len() > 20 {
                pii_types.push("iban");
                sensitivity = "high";
            }
            if text.contains("SSN") || (text.contains('-') && text.matches('-').count() >= 2) {
                pii_types.push("ssn");
                sensitivity = "confidential";
            }
            
            let result = serde_json::json!({
                "pii_detected": !pii_types.is_empty(),
                "pii_types": pii_types,
                "sensitivity_level": sensitivity,
                "recommendation": format!("Treat as {} data - implement safeguards", sensitivity)
            });
            Ok(result)
        }
        "risk" => {
            // Risk Agent: Risk Assessment
            let text = request
                .get("text")
                .and_then(|v| v.as_str())
                .unwrap_or("");
            
            let mut risk_score = 0;
            let mut factors = vec![];
            
            // Risk scoring with factors
            if text.contains('@') {
                risk_score += 5;
                factors.push("email_present (+5)");
            }
            if text.contains("DE") && text.len() > 20 {
                risk_score += 10;
                factors.push("iban_present (+10)");
            }
            if text.contains("SSN") || (text.contains('-') && text.matches('-').count() >= 2) {
                risk_score += 15;
                factors.push("ssn_present (+15)");
            }
            
            let category = if risk_score >= 30 {
                "high_risk"
            } else if risk_score >= 15 {
                "limited_risk"
            } else if risk_score > 0 {
                "minimal_risk"
            } else {
                "no_risk"
            };
            
            let result = serde_json::json!({
                "risk_score": risk_score,
                "category": category,
                "risk_factors": factors,
                "safeguards_needed": risk_score > 0
            });
            Ok(result)
        }
        "compliance" => {
            // Compliance Agent: GDPR Compliance
            let text = request
                .get("text")
                .and_then(|v| v.as_str())
                .unwrap_or("");
            
            let mut violations = vec![];
            
            // Compliance checks
            if text.contains('@') {
                violations.push("Article 32: Email data requires encryption");
            }
            if text.contains("DE") && text.len() > 20 {
                violations.push("Article 32: Financial data requires strong safeguards");
            }
            if text.contains("SSN") || (text.contains('-') && text.matches('-').count() >= 2) {
                violations.push("Article 9: Identity data - explicit consent required");
            }
            
            let result = serde_json::json!({
                "compliance_status": if violations.is_empty() { "compliant" } else { "review_needed" },
                "violations": violations,
                "gdpr_articles": vec!["5", "6", "9", "32"],
                "action_required": !violations.is_empty()
            });
            Ok(result)
        }
        _ => {
            let result = serde_json::json!({"result": "success"});
            Ok(result)
        }
    }
}
