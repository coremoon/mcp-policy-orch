# Policy: Data Governance - GDPR Compliance
# Purpose: Ensure GDPR Articles compliance for data processing
# Scope: Articles 5, 6, 9, 32, 33-34, 44-49

package datagovernance

# Default: require compliance checking
default compliant = false

# Article 6: Legal Basis - Must have one of these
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

# Article 9: Special Categories - Need extra consent/conditions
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

# Article 32: Security Measures - Must implement safeguards
has_encryption {
    input.encryption == true
}

has_access_control {
    input.access_control == true
}

has_audit_log {
    input.audit_logging == true
}

# Article 33-34: Breach Notification - Must notify within 72 hours
requires_notification {
    input.high_risk == true
}

# Articles 44-49: Data Transfers - Must be to adequate countries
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
