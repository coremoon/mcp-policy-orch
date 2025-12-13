"""
Risk Agent - EU AI Act Compliance & Risk Assessment
Features:
- Risk scoring (0-100)
- Prohibited practices detection
- High-risk area identification
- Safeguards recommendation
"""
import asyncio
import logging
import os
import json
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum

import httpx
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

CONTROL_PLANE_URL = os.getenv("CONTROL_PLANE_URL", "http://control-plane:3000")

# ============================================================================
# RISK SCORING ENGINE
# ============================================================================

class RiskCategory(Enum):
    MINIMAL_RISK = "minimal_risk"
    LIMITED_RISK = "limited_risk"
    HIGH_RISK = "high_risk"
    PROHIBITED = "prohibited"

class RiskAssessmentEngine:
    """Analyzes operations for EU AI Act compliance"""
    
    # Risk factors and their weights
    RISK_FACTORS = {
        "automated_decision": 8,
        "personal_data": 7,
        "vulnerable_group": 6,
        "biometric_data": 9,
        "large_scale": 5,
        "third_country_transfer": 6,
        "real_time_processing": 5,
        "criminal_justice": 10,
        "automated_profiling": 7,
        "third_party_data": 4,
    }
    
    # High-risk areas
    HIGH_RISK_AREAS = [
        "biometric_identification",
        "employment_decisions",
        "education_access",
        "credit_decisions",
        "criminal_justice",
        "migration_border_control",
        "critical_infrastructure",
        "law_enforcement",
    ]
    
    # Prohibited practices
    PROHIBITED_PRACTICES = [
        "mass_biometric_surveillance",
        "social_credit_scoring",
        "exploiting_vulnerabilities",
        "subliminal_manipulation",
    ]

    @staticmethod
    def assess_operation(operation_data: Dict) -> Dict:
        """
        Comprehensive risk assessment of an operation
        Returns: risk_score (0-100), category, findings, safeguards
        """
        risk_score = 0
        findings = []
        risk_factors_detected = []
        
        logger.info(f"⚠️ Assessing operation: {operation_data.get('name', 'unnamed')}")
        
        # Step 1: Check for prohibited practices
        logger.info("  Checking for prohibited practices...")
        for practice in RiskAssessmentEngine.PROHIBITED_PRACTICES:
            if operation_data.get(practice):
                findings.append(f"❌ PROHIBITED: {practice}")
                risk_score = 100  # Maximum
        
        # Step 2: Score risk factors
        logger.info("  Scoring risk factors...")
        for factor, weight in RiskAssessmentEngine.RISK_FACTORS.items():
            if operation_data.get(factor):
                risk_score += weight
                risk_factors_detected.append(f"{factor} (+{weight} pts)")
                logger.info(f"    - {factor}: +{weight} pts")
        
        # Step 3: Check high-risk areas
        logger.info("  Checking high-risk areas...")
        high_risk_areas_found = []
        for area in RiskAssessmentEngine.HIGH_RISK_AREAS:
            if operation_data.get(area):
                high_risk_areas_found.append(area)
                findings.append(f"⚠️ High-Risk Area: {area}")
                logger.info(f"    - {area}")
        
        # Step 4: Cap score at 100
        risk_score = min(risk_score, 100)
        
        # Step 5: Categorize
        logger.info(f"  Final score: {risk_score}/100")
        if risk_score >= 50 or len([f for f in findings if "PROHIBITED" in f]) > 0:
            category = RiskCategory.PROHIBITED
            category_label = "🔴 PROHIBITED"
        elif risk_score >= 30:
            category = RiskCategory.HIGH_RISK
            category_label = "🔴 HIGH_RISK"
        elif risk_score >= 15:
            category = RiskCategory.LIMITED_RISK
            category_label = "🟡 LIMITED_RISK"
        else:
            category = RiskCategory.MINIMAL_RISK
            category_label = "🟢 MINIMAL_RISK"
        
        logger.info(f"  Category: {category_label}")
        
        # Step 6: Generate safeguards
        logger.info("  Generating safeguards...")
        safeguards = RiskAssessmentEngine.get_safeguards(category, high_risk_areas_found)
        
        result = {
            "operation": operation_data.get("name", "unnamed"),
            "risk_score": risk_score,
            "category": category.value,
            "category_label": category_label,
            "risk_factors": risk_factors_detected,
            "high_risk_areas": high_risk_areas_found,
            "findings": findings,
            "safeguards": safeguards,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "analyzed"
        }
        
        logger.info(f"  ✅ Assessment complete")
        return result
    
    @staticmethod
    def get_safeguards(category: RiskCategory, high_risk_areas: List[str]) -> List[str]:
        """Generate required safeguards based on risk category"""
        safeguards = []
        
        if category == RiskCategory.PROHIBITED:
            safeguards.append("❌ OPERATION NOT PERMITTED - Seek legal counsel immediately")
            return safeguards
        
        if category == RiskCategory.MINIMAL_RISK:
            safeguards.append("✅ Standard data protection measures sufficient")
            return safeguards
        
        if category == RiskCategory.LIMITED_RISK:
            safeguards.extend([
                "✅ Transparency: Inform users about AI use",
                "✅ Logging: Document all operations",
                "✅ Information: Provide user information about AI system"
            ])
        
        if category == RiskCategory.HIGH_RISK:
            safeguards.extend([
                "🔴 Data Protection Impact Assessment (DPIA) REQUIRED",
                "🔴 Human review mandatory for all decisions",
                "🔴 Transparency documentation required",
                "🔴 Right to explanation for users",
                "🔴 Non-discrimination testing required",
                "🔴 Regular bias monitoring",
                "🔴 Audit trail logging",
                "🔴 Risk management system"
            ])
            
            # Area-specific safeguards
            if "employment_decisions" in high_risk_areas:
                safeguards.append("📋 Employment-specific: Fair hiring procedures, appeal mechanism")
            if "credit_decisions" in high_risk_areas:
                safeguards.append("💳 Credit-specific: Creditworthiness assessment procedures")
            if "criminal_justice" in high_risk_areas:
                safeguards.append("⚖️ Criminal Justice-specific: Judicial oversight required")
            if "biometric_identification" in high_risk_areas:
                safeguards.append("🔒 Biometric-specific: Explicit authorization required")
        
        return safeguards

# ============================================================================
# RISK AGENT
# ============================================================================

class RiskAgent:
    def __init__(self):
        self.session: Optional[httpx.AsyncClient] = None
        self.agent_id = None
        logger.info("⚠️ Risk Agent initialized (EU AI Act Compliance)")

    async def start(self):
        """Start and register with control plane"""
        self.session = httpx.AsyncClient(timeout=10.0)
        try:
            response = await self.session.post(
                f"{CONTROL_PLANE_URL}/agents",
                json={
                    "name": "risk-agent",
                    "agent_type": "risk",
                    "endpoint": "http://localhost:8003",
                    "capabilities": [
                        "risk_assessment",
                        "eu_ai_act_compliance",
                        "scoring",
                        "safeguards"
                    ]
                }
            )
            if response.status_code in [200, 201]:
                data = response.json()
                self.agent_id = data.get("id")
                action = "updated" if response.status_code == 200 else "created"
                logger.info(f"✅ Risk Agent {action}: {self.agent_id}")
        except Exception as e:
            logger.error(f"❌ Registration error: {e}")

    async def assess_operation(self, operation_data: Dict) -> Dict:
        """Assess operation risk"""
        return RiskAssessmentEngine.assess_operation(operation_data)

    async def stop(self):
        """Stop agent"""
        if self.session:
            await self.session.aclose()

async def main():
    """Main entry point - runs forever"""
    logger.info("🚀 Starting Risk Agent")
    
    agent = RiskAgent()
    
    try:
        await agent.start()
        
        # Keep agent running forever
        logger.info("✅ Risk Agent is running and ready for risk assessments")
        
        # Simulate periodic health checks
        while True:
            await asyncio.sleep(30)
            logger.info("💚 Risk Agent healthy - monitoring...")
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
    finally:
        await agent.stop()
        logger.info("🛑 Risk Agent stopped")

if __name__ == "__main__":
    asyncio.run(main())
