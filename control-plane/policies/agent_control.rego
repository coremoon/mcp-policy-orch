# Policy: Agent Control Access Rules
# Purpose: Define which agents can execute which tools and access which data
# Compliance: Foundational for system security and audit trail

package agentcontrol

# Default deny - explicitly allow only approved actions
default allow = false

# Rule 1: Research agent can access non-sensitive data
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

# Rule 2: Compliance agent has elevated access for audit purposes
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

# Rule 3: Data guard agent manages GDPR/privacy operations
allow {
    input.agent_type == "data_guard"
}

# Rule 4: Risk assessment agent with restrictions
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

# Deny: Research agents cannot access personal data
deny {
    input.agent_type == "research"
    input.data_sensitivity == "personal"
}
