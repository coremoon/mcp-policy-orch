"""
Research Agent - Enhanced with control-plane integration
"""
import asyncio
import logging
import os
import json
from datetime import datetime
from typing import Optional

import httpx
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
load_dotenv()

CONTROL_PLANE_URL = os.getenv("CONTROL_PLANE_URL", "http://control-plane:3000")
AGENT_NAME = "research-agent"
AGENT_TYPE = "research"

class ResearchAgent:
    def __init__(self, agent_id: str = "research-001"):
        self.agent_id = agent_id
        self.session: Optional[httpx.AsyncClient] = None
        logger.info(f"🔬 Research Agent initialized: {agent_id}")

    async def start(self):
        """Start and register with control plane"""
        self.session = httpx.AsyncClient(timeout=10.0)
        
        try:
            registration = {
                "name": AGENT_NAME,
                "agent_type": AGENT_TYPE,
                "endpoint": "http://localhost:8001",
                "capabilities": ["search", "query", "llm_call"]
            }
            
            response = await self.session.post(
                f"{CONTROL_PLANE_URL}/agents",
                json=registration
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                self.agent_id = data.get("id", self.agent_id)
                action = "updated" if response.status_code == 200 else "created"
                logger.info(f"✅ Agent {action}: {self.agent_id}")
            else:
                logger.warning(f"⚠️ Registration status: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Registration error: {e}")

    async def stop(self):
        """Stop agent"""
        if self.session:
            await self.session.aclose()
        logger.info("🛑 Research Agent stopped")

    async def health_check(self):
        """Check control plane health"""
        try:
            response = await self.session.get(f"{CONTROL_PLANE_URL}/health")
            if response.status_code == 200:
                logger.info(f"✅ Control plane is healthy")
                return True
        except Exception as e:
            logger.error(f"❌ Health check failed: {e}")
        return False

    async def evaluate_policy(self, tool: str, data_sensitivity: str) -> bool:
        """Check if tool execution is allowed by policy"""
        try:
            response = await self.session.post(
                f"{CONTROL_PLANE_URL}/policies/evaluate",
                json={
                    "agent_type": AGENT_TYPE,
                    "tool": tool,
                    "data_sensitivity": data_sensitivity
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                allowed = data.get("decision") == "allow"
                logger.info(f"🔐 Policy evaluation: {data.get('reason')}")
                return allowed
            else:
                logger.error(f"❌ Policy evaluation failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Policy error: {e}")
            return False

    async def execute_tool(self, tool: str, data_sensitivity: str = "low") -> dict:
        """Execute a tool via control plane"""
        try:
            # First: Check policy
            if not await self.evaluate_policy(tool, data_sensitivity):
                logger.warning(f"🚫 Policy denied execution of {tool}")
                return {"status": "denied", "reason": "Policy violation"}

            # Second: Execute via control plane
            response = await self.session.post(
                f"{CONTROL_PLANE_URL}/execute",
                json={
                    "agent_id": self.agent_id,
                    "tool": tool,
                    "data_sensitivity": data_sensitivity
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ Tool executed: {tool}")
                return result
            else:
                logger.error(f"❌ Execution failed: {response.status_code}")
                return {"status": "failed", "error": f"HTTP {response.status_code}"}
                
        except Exception as e:
            logger.error(f"❌ Execution error: {e}")
            return {"status": "error", "error": str(e)}

    async def list_agents(self):
        """List registered agents"""
        try:
            response = await self.session.get(f"{CONTROL_PLANE_URL}/agents")
            if response.status_code == 200:
                agents = response.json()
                logger.info(f"📊 Registered agents: {len(agents)}")
                return agents
        except Exception as e:
            logger.error(f"Error listing agents: {e}")
        return []

async def main():
    """Main entry point"""
    logger.info("🚀 Starting Research Agent")
    
    agent = ResearchAgent(agent_id="research-001")
    
    try:
        await agent.start()
        
        # Health check
        if await agent.health_check():
            logger.info("✅ Connected to control plane")
            
            # List agents
            agents = await agent.list_agents()
            logger.info(f"Found {len(agents)} agents")
            
            # Execute some tools
            logger.info("\n🔬 Testing tool execution...")
            
            # Low sensitivity tool - should pass
            result1 = await agent.execute_tool("search", data_sensitivity="low")
            logger.info(f"Search result: {result1}")
            
            # Medium sensitivity tool - should pass
            result2 = await agent.execute_tool("query", data_sensitivity="medium")
            logger.info(f"Query result: {result2}")
            
            # Personal data tool - might be denied
            result3 = await agent.execute_tool("llm_call", data_sensitivity="personal")
            logger.info(f"LLM result: {result3}")
        
        # Keep running
        await asyncio.sleep(5)
        
    finally:
        await agent.stop()

if __name__ == "__main__":
    asyncio.run(main())
