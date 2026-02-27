"""
AI Agents for the council debate system
"""
from typing import List
from .schema import Message, AgentConfig
from .llm import LLMClient
from . import prompts


def get_default_agents() -> tuple[List[AgentConfig], AgentConfig]:
    """
    Get the default agent configurations for the council
    
    Returns:
        tuple: (list of debate agents, judge agent)
    """
    debate_agents = [
        AgentConfig(
            name="Analyst",
            system_prompt=prompts.ANALYST_PROMPT,
            style_tags=["structured", "analytical", "data-driven"]
        ),
        AgentConfig(
            name="Skeptic",
            system_prompt=prompts.SKEPTIC_PROMPT,
            style_tags=["critical", "risk-aware", "challenging"]
        ),
        AgentConfig(
            name="Coach",
            system_prompt=prompts.COACH_PROMPT,
            style_tags=["practical", "action-oriented", "implementable"]
        ),
        AgentConfig(
            name="Empath",
            system_prompt=prompts.EMPATH_PROMPT,
            style_tags=["supportive", "clarifying", "accessible"]
        )
    ]
    
    judge_agent = AgentConfig(
        name="Judge",
        system_prompt=prompts.JUDGE_PROMPT,
        style_tags=["synthesizing", "decisive", "balanced"]
    )
    
    return debate_agents, judge_agent


class BaseAgent:
    """Base class for debate agents"""
    
    def __init__(self, config: AgentConfig, llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
    
    def generate_response(self, question: str, debate_history: List[Message], system_prompt: str) -> str:
        """Generate a response based on the question and debate history"""
        # Build context from debate history
        context = self._build_context(question, debate_history)
        
        # Generate response using LLM
        response = self.llm.generate(
            prompt=context,
            system_prompt=system_prompt,
            temperature=self.config.temperature
        )
        
        return response
    
    def _build_context(self, question: str, debate_history: List[Message]) -> str:
        """Build context string from debate history"""
        context = f"Question: {question}\n\n"
        
        if debate_history:
            context += "Debate history:\n"
            for msg in debate_history:
                context += f"[{msg.agent_role}]: {msg.content}\n\n"
        
        context += f"Your role: {self.config.role}\n"
        context += f"Your perspective: {self.config.perspective}\n\n"
        context += "Provide your response:"
        
        return context


class DebateAgent(BaseAgent):
    """An agent that participates in debates"""
    
    def argue(self, question: str, debate_history: List[Message], prompt: str) -> Message:
        """Generate an argument"""
        response = self.generate_response(question, debate_history, prompt)
        
        return Message(
            agent_id=self.config.agent_id,
            agent_role=self.config.role,
            content=response,
            message_type="argument"
        )
    
    def counter(self, question: str, debate_history: List[Message], prompt: str) -> Message:
        """Generate a counter-argument"""
        response = self.generate_response(question, debate_history, prompt)
        
        return Message(
            agent_id=self.config.agent_id,
            agent_role=self.config.role,
            content=response,
            message_type="counter"
        )


class JudgeAgent(BaseAgent):
    """An agent that judges the debate and provides final answer"""
    
    def judge(self, question: str, debate_history: List[Message], prompt: str) -> tuple[str, str]:
        """
        Judge the debate and provide final answer
        
        Returns:
            tuple: (final_answer, reasoning)
        """
        response = self.generate_response(question, debate_history, prompt)
        
        # Parse response to extract answer and reasoning
        # Simple parsing - in production, use more robust method
        if "ANSWER:" in response and "REASONING:" in response:
            parts = response.split("REASONING:")
            answer = parts[0].replace("ANSWER:", "").strip()
            reasoning = parts[1].strip()
        else:
            answer = response
            reasoning = "No explicit reasoning provided"
        
        return answer, reasoning
