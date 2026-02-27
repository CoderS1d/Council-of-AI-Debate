"""
Data schemas for the council system
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict
from datetime import datetime
import uuid


class Message(BaseModel):
    """A single message in LLM chat format"""
    role: str  # "system", "user", "assistant"
    content: str
    name: Optional[str] = None  # Optional agent name


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    name: str
    system_prompt: str
    style_tags: List[str] = Field(default_factory=list)


class AgentReply(BaseModel):
    """An agent's reply to the question"""
    agent_name: str
    content: str
    reasoning: Optional[str] = None
    citations: Optional[List[str]] = None


class DebateTurn(BaseModel):
    """A single turn in the debate"""
    turn_index: int
    speaker: str
    content: str
    targets: List[str] = Field(default_factory=list)  # Which agents this is directed at


class CouncilRun(BaseModel):
    """Complete record of a council debate run"""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    provider: str
    model_map: Dict[str, str]  # agent_name -> model_name
    agent_replies: List[AgentReply] = Field(default_factory=list)
    debate_log: List[DebateTurn] = Field(default_factory=list)
    judge_final: Optional[str] = None
    preference_order: Optional[List[str]] = None  # Predicted preference order of agent names
    personalization_note: Optional[str] = None  # Note to judge about user preferences
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


# Legacy schemas for backward compatibility
class DebateState(BaseModel):
    """Current state of a debate (legacy)"""
    question: str
    messages: List[Message] = Field(default_factory=list)
    final_answer: Optional[str] = None
    judge_reasoning: Optional[str] = None
    status: Literal["pending", "in_progress", "completed"] = "pending"
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class LLMConfig(BaseModel):
    """LLM provider configuration"""
    provider: Literal["deepseek", "ollama"]
    model_name: str
    api_key: Optional[str] = None
    base_url: str
    temperature: float = 0.7
    max_tokens: int = 1000
