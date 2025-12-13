# Policy: EU AI Act Compliance
# Purpose: Assess AI system risk levels and required safeguards
# Reference: Artificial Intelligence Act (EU) 2024/1689

package euaiact

# Risk Assessment Scale: 0-100
# 0-10: Minimal Risk
# 11-30: Limited Risk
# 31-70: High Risk
# 71-100: Prohibited

# PROHIBITED PRACTICES: Score 100 - NOT ALLOWED
prohibited_practice {
    input.practice == "mass_surveillance"
}

prohibited_practice {
    input.practice == "social_scoring"
}

prohibited_practice {
    input.practice == "subliminal_manipulation"
}

# Scoring: Mass Surveillance
mass_surveillance_score = 100 {
    input.practice == "mass_surveillance"
}

# Scoring: Social Scoring
social_scoring_score = 100 {
    input.practice == "social_scoring"
}

# Scoring: Subliminal Manipulation
subliminal_score = 100 {
    input.practice == "subliminal_manipulation"
}

# HIGH-RISK CATEGORIES: 50-70 points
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

# Employment decisions: High risk
employment_risk = 60 {
    input.category == "employment_decisions"
}

# Credit scoring: High risk
credit_risk = 55 {
    input.category == "credit_scoring"
}

# Criminal justice: Very high risk
criminal_risk = 65 {
    input.category == "criminal_justice"
}

# Biometric identification: High risk
biometric_risk = 60 {
    input.category == "biometric_identification"
}

# Emotion recognition: High risk
emotion_risk = 50 {
    input.category == "emotion_recognition"
}

# LIMITED-RISK: 15-30 points
limited_risk {
    input.category == "content_moderation"
}

limited_risk {
    input.category == "resume_screening"
}

limited_risk {
    input.category == "product_recommendation"
}

# Scoring factors: Transparency
add_transparency_score = 10 {
    input.has_transparency == true
}

add_transparency_score = 0 {
    input.has_transparency == false
}

# Scoring factors: Human oversight
add_oversight_score = 15 {
    input.has_human_oversight == true
}

add_oversight_score = 0 {
    input.has_human_oversight == false
}

# Scoring factors: Explainability
add_explainability_score = 10 {
    input.has_explainability == true
}

add_explainability_score = 0 {
    input.has_explainability == false
}

# Required safeguards for High-Risk
requires_dpia {
    high_risk_category
}

requires_human_review {
    high_risk_category
}

requires_logging {
    high_risk_category
}

# Minimal risk: Default for non-listed systems
minimal_risk {
    not high_risk_category
    not limited_risk
    not prohibited_practice
}

minimal_risk_score = 5 {
    minimal_risk
}
