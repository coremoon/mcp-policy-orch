"""
Data Guard Agent - Intelligent PII Detection & GDPR Compliance
Features:
- PII Detection (Email, Phone, SSN, Credit Cards, etc.)
- Sensitivity Classification (low/medium/high/personal/confidential)
- Access Control Matrix (which agent can access what data)
- Audit Logging
"""
import asyncio
import logging
import os
import re
import json
from typing import Optional, Dict, List, Tuple
from datetime import datetime
from enum import Enum

import httpx
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

CONTROL_PLANE_URL = os.getenv("CONTROL_PLANE_URL", "http://control-plane:3000")

# ============================================================================
# SENSITIVITY LEVELS & ACCESS CONTROL
# ============================================================================

class DataSensitivity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    PERSONAL = "personal"
    CONFIDENTIAL = "confidential"

AGENT_DATA_PERMISSIONS = {
    "research": [DataSensitivity.LOW, DataSensitivity.MEDIUM],
    "compliance": [DataSensitivity.LOW, DataSensitivity.MEDIUM, DataSensitivity.HIGH],
    "risk": [DataSensitivity.LOW, DataSensitivity.MEDIUM, DataSensitivity.HIGH],
    "data_guard": [DataSensitivity.LOW, DataSensitivity.MEDIUM, DataSensitivity.HIGH, DataSensitivity.PERSONAL, DataSensitivity.CONFIDENTIAL],
}

# ============================================================================
# PII DETECTION PATTERNS
# ============================================================================

class PIIDetector:
    """Detects Personally Identifiable Information in text"""
    
    PATTERNS = {
        "email": r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        "phone": r'\+?1?\s*\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "credit_card": r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        "iban": r'\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b',
        "ipv4": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        "passport": r'\b[A-Z]{1,2}\d{6,9}\b',
        "drivers_license": r'\b[A-Z]{1,2}\d{5,8}\b',
    }

    @staticmethod
    def detect_pii(text: str) -> Dict[str, List[str]]:
        """Detect all PII in text"""
        findings = {}
        text_lower = str(text).lower()
        
        for pii_type, pattern in PIIDetector.PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                findings[pii_type] = matches[:3]
        
        return findings

    @staticmethod
    def has_pii(text: str) -> bool:
        """Check if text contains ANY PII"""
        return bool(PIIDetector.detect_pii(text))

# ============================================================================
# SENSITIVITY CLASSIFICATION
# ============================================================================

class SensitivityClassifier:
    """Classifies data sensitivity level based on PII found"""
    
    @staticmethod
    def classify(text: str) -> Tuple[DataSensitivity, Dict]:
        """Classify text and return sensitivity level with details"""
        findings = PIIDetector.detect_pii(text)
        
        if not findings:
            return DataSensitivity.LOW, {"pii_found": False, "reason": "No PII detected"}
        
        risk_score = 0
        pii_types = []
        
        for low_risk in ["email", "ipv4"]:
            if low_risk in findings:
                risk_score += 1
                pii_types.append(low_risk)
        
        for medium_risk in ["phone"]:
            if medium_risk in findings:
                risk_score += 2
                pii_types.append(medium_risk)
        
        for high_risk in ["ssn", "credit_card", "iban", "passport", "drivers_license"]:
            if high_risk in findings:
                risk_score += 3
                pii_types.append(high_risk)
        
        if risk_score == 0:
            level = DataSensitivity.LOW
        elif risk_score <= 2:
            level = DataSensitivity.MEDIUM
        elif risk_score <= 4:
            level = DataSensitivity.HIGH
        elif risk_score <= 6:
            level = DataSensitivity.PERSONAL
        else:
            level = DataSensitivity.CONFIDENTIAL
        
        return level, {
            "pii_found": True,
            "pii_types": pii_types,
            "risk_score": risk_score,
            "pii_samples": findings,
            "reason": f"Found {len(pii_types)} PII types: {', '.join(pii_types)}"
        }

# ============================================================================
# ACCESS CONTROL & POLICY ENFORCEMENT
# ============================================================================

class AccessController:
    """Controls which agents can access which data"""
    
    @staticmethod
    def can_access(agent_type: str, data_sensitivity: DataSensitivity) -> Tuple[bool, str]:
        """Check if agent can access data with given sensitivity"""
        allowed_levels = AGENT_DATA_PERMISSIONS.get(agent_type, [])
        
        if DataSensitivity(data_sensitivity.value) in allowed_levels:
            return True, f"Agent '{agent_type}' can access {data_sensitivity.value} data"
        else:
            allowed_str = ", ".join([level.value for level in allowed_levels])
            return False, f"Agent '{agent_type}' can only access: {allowed_str}. Requested: {data_sensitivity.value}"

# ============================================================================
# DATA GUARD AGENT
# ============================================================================

class DataGuardAgent:
    def __init__(self):
        self.session: Optional[httpx.AsyncClient] = None
        self.agent_id = None
        self.audit_log: List[Dict] = []
        logger.info("🔐 Data Guard Agent initialized")

    async def start(self):
        """Start and register with control plane"""
        self.session = httpx.AsyncClient(timeout=10.0)
        try:
            response = await self.session.post(
                f"{CONTROL_PLANE_URL}/agents",
                json={
                    "name": "data-guard-agent",
                    "agent_type": "data_guard",
                    "endpoint": "http://localhost:8004",
                    "capabilities": [
                        "data_classification",
                        "pii_detection",
                        "access_control",
                        "gdpr_compliance"
                    ]
                }
            )
            if response.status_code in [200, 201]:
                data = response.json()
                self.agent_id = data.get("id")
                action = "updated" if response.status_code == 200 else "created"
                logger.info(f"✅ Data Guard Agent {action}: {self.agent_id}")
        except Exception as e:
            logger.error(f"❌ Registration error: {e}")

    async def classify_data(self, data: str, agent_type: str = "research") -> Dict:
        """Classify data sensitivity and check access control"""
        sensitivity_level, classification_details = SensitivityClassifier.classify(data)
        can_access, access_reason = AccessController.can_access(agent_type, sensitivity_level)
        
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent_type": agent_type,
            "data_sensitivity": sensitivity_level.value,
            "access_allowed": can_access,
            "pii_detected": classification_details.get("pii_found", False),
            "pii_types": classification_details.get("pii_types", [])
        }
        self.audit_log.append(audit_entry)
        
        result = {
            "classification": {
                "sensitivity_level": sensitivity_level.value,
                "contains_pii": classification_details.get("pii_found", False),
                "pii_types": classification_details.get("pii_types", []),
                "recommendation": self._get_recommendation(sensitivity_level)
            },
            "access_control": {
                "agent_type": agent_type,
                "can_access": can_access,
                "reason": access_reason
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return result

    def _get_recommendation(self, sensitivity_level: DataSensitivity) -> str:
        """Get security recommendation based on sensitivity"""
        recommendations = {
            DataSensitivity.LOW: "Standard processing allowed",
            DataSensitivity.MEDIUM: "Encryption and access control recommended",
            DataSensitivity.HIGH: "Strong encryption and approval required",
            DataSensitivity.PERSONAL: "GDPR compliance mandatory",
            DataSensitivity.CONFIDENTIAL: "Restricted access required"
        }
        return recommendations.get(sensitivity_level, "Unknown")

    async def stop(self):
        """Stop agent"""
        if self.session:
            await self.session.aclose()

async def main():
    """Main entry point - runs forever"""
    logger.info("🚀 Starting Data Guard Agent")
    
    agent = DataGuardAgent()
    
    try:
        await agent.start()
        
        # Keep agent running forever
        logger.info("✅ Data Guard Agent is running and monitoring for data classification requests")
        
        # Simulate periodic health checks
        while True:
            await asyncio.sleep(30)
            logger.info("💚 Data Guard Agent healthy - monitoring...")
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
    finally:
        await agent.stop()
        logger.info("🛑 Data Guard Agent stopped")

if __name__ == "__main__":
    asyncio.run(main())
