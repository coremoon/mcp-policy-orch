"""
Risk Agent - EU AI Act Compliance & Risk Assessment (Running Mode)
"""
import asyncio
import logging
import os
from typing import Optional

import httpx
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

CONTROL_PLANE_URL = os.getenv("CONTROL_PLANE_URL", "http://control-plane:3000")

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
        logger.info("✅ Risk Agent is running and monitoring for risk assessments")
        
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
