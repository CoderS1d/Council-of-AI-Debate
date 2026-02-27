"""
Orchestrates the multi-agent debate process
"""
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path
from .schema import CouncilRun, AgentReply, DebateTurn, Message
from .agents import get_default_agents
from .llm import LLMClient, LLMConfig, create_llm_client_from_env


def run_council(
    question: str,
    provider_choice: str = "ollama",
    model_choice_map: Optional[Dict[str, str]] = None,
    temperature: float = 0.7,
    debate_rounds: int = 2,
    use_personalization: bool = False
) -> CouncilRun:
    """
    Run a complete council debate on a question
    
    Args:
        question: The question to debate
        provider_choice: "deepseek" or "ollama"
        model_choice_map: Optional dict mapping agent names to model names
        temperature: Temperature for LLM generation
        debate_rounds: Number of debate rounds (default 2)
        use_personalization: If True and model exists, reorder by predicted preference
        
    Returns:
        CouncilRun with complete debate history
    """
    # Initialize the run
    run = CouncilRun(
        question=question,
        provider=provider_choice,
        model_map=model_choice_map or {}
    )
    
    # Get agent configurations
    debate_agents, judge_agent = get_default_agents()
    
    # Create LLM client
    llm_client = create_llm_client_from_env()
    
    # Phase A: Get initial answers from each agent
    print(f"🤖 Phase A: Initial answers from {len(debate_agents)} agents...")
    for agent in debate_agents:
        messages = [
            Message(role="system", content=agent.system_prompt),
            Message(role="user", content=f"Question: {question}\n\nProvide your initial answer (max 150 words).")
        ]
        
        try:
            result = llm_client.chat(
                messages=[m.model_dump() for m in messages],
                temperature=temperature
            )
            
            reply = AgentReply(
                agent_name=agent.name,
                content=result.content
            )
            run.agent_replies.append(reply)
            print(f"  ✓ {agent.name} responded")
            
        except Exception as e:
            print(f"  ✗ {agent.name} failed: {e}")
            reply = AgentReply(
                agent_name=agent.name,
                content=f"[Error: {str(e)}]"
            )
            run.agent_replies.append(reply)
    
    # Personalization: Reorder replies by predicted preference
    if use_personalization:
        model_path = Path("models/ranker.joblib")
        if model_path.exists():
            print(f"\n🎯 Personalization: Loading trained model...")
            try:
                from training.train_ranker import ResponseRanker
                ranker = ResponseRanker.load(str(model_path))
                
                # Score each reply
                scored_replies = []
                for reply in run.agent_replies:
                    score = ranker.predict(question, reply.content)
                    scored_replies.append((reply, score))
                    print(f"  {reply.agent_name}: {score:.2f}")
                
                # Sort by score (descending)
                scored_replies.sort(key=lambda x: x[1], reverse=True)
                
                # Reorder replies
                run.agent_replies = [reply for reply, score in scored_replies]
                run.preference_order = [reply.agent_name for reply in run.agent_replies]
                
                # Generate personalization note for judge
                top_agent = run.agent_replies[0].agent_name
                avg_top_score = scored_replies[0][1]
                
                if avg_top_score >= 4.0:
                    preference_style = "highly detailed and thorough"
                elif top_agent == "Analyst":
                    preference_style = "analytical and data-driven"
                elif top_agent == "Coach":
                    preference_style = "practical and actionable"
                elif top_agent == "Empath":
                    preference_style = "empathetic and human-centered"
                elif top_agent == "Skeptic":
                    preference_style = "critical and questioning"
                else:
                    preference_style = "balanced and comprehensive"
                
                run.personalization_note = (
                    f"Note: Based on past feedback, user tends to prefer {preference_style} responses. "
                    f"The {top_agent}'s perspective may resonate most with them."
                )
                
                print(f"  ✓ Reordered by preference: {' > '.join(run.preference_order)}")
                print(f"  ✓ Style preference: {preference_style}")
                
            except Exception as e:
                print(f"  ✗ Personalization failed: {e}")
        else:
            print(f"\n⚠️  Personalization requested but no model found at {model_path}")
    
    # Phase B: Debate rounds
    print(f"\n💬 Phase B: Running {debate_rounds} debate rounds...")
    turn_index = 0
    
    for round_num in range(1, debate_rounds + 1):
        print(f"  Round {round_num}:")
        
        for agent in debate_agents:
            turn_index += 1
            
            # Build context with other agents' positions
            context = _build_debate_context(question, run.agent_replies, run.debate_log, agent.name)
            
            messages = [
                Message(role="system", content=agent.system_prompt),
                Message(role="user", content=context)
            ]
            
            try:
                result = llm_client.chat(
                    messages=[m.model_dump() for m in messages],
                    temperature=temperature
                )
                
                # Extract targets (agents mentioned in response)
                targets = _extract_mentioned_agents(result.content, [a.name for a in debate_agents])
                
                turn = DebateTurn(
                    turn_index=turn_index,
                    speaker=agent.name,
                    content=result.content,
                    targets=targets
                )
                run.debate_log.append(turn)
                print(f"    ✓ {agent.name} → {targets if targets else 'all'}")
                
            except Exception as e:
                print(f"    ✗ {agent.name} failed: {e}")
                turn = DebateTurn(
                    turn_index=turn_index,
                    speaker=agent.name,
                    content=f"[Error: {str(e)}]",
                    targets=[]
                )
                run.debate_log.append(turn)
    
    # Phase C: Judge produces final answer
    print(f"\n⚖️  Phase C: Judge synthesizing final answer...")
    judge_context = _build_judge_context(
        question, 
        run.agent_replies, 
        run.debate_log,
        run.personalization_note
    )
    
    messages = [
        Message(role="system", content=judge_agent.system_prompt),
        Message(role="user", content=judge_context)
    ]
    
    try:
        result = llm_client.chat(
            messages=[m.model_dump() for m in messages],
            temperature=0.5  # Lower temperature for judge
        )
        
        run.judge_final = result.content
        print(f"  ✓ Judge completed")
        
    except Exception as e:
        print(f"  ✗ Judge failed: {e}")
        run.judge_final = f"[Error: {str(e)}]"
    
    run.completed_at = datetime.now()
    print(f"\n✅ Council debate completed!")
    
    return run


def _build_debate_context(
    question: str,
    agent_replies: List[AgentReply],
    debate_log: List[DebateTurn],
    current_agent_name: str
) -> str:
    """Build context for an agent's debate turn"""
    context = f"QUESTION: {question}\n\n"
    
    # Add other agents' initial positions
    context += "INITIAL POSITIONS:\n"
    for reply in agent_replies:
        if reply.agent_name != current_agent_name:
            context += f"[{reply.agent_name}]: {reply.content}\n\n"
    
    # Add recent debate history (last 4 turns)
    if debate_log:
        context += "RECENT DEBATE:\n"
        recent_turns = debate_log[-4:] if len(debate_log) > 4 else debate_log
        for turn in recent_turns:
            if turn.speaker != current_agent_name:
                context += f"[{turn.speaker}]: {turn.content}\n\n"
    
    context += f"\nYour turn, {current_agent_name}. Respond to the other agents (max 120 words). "
    context += "Reference specific agents by name and challenge at least one point."
    
    return context


def _build_judge_context(
    question: str,
    agent_replies: List[AgentReply],
    debate_log: List[DebateTurn],
    personalization_note: Optional[str] = None
) -> str:
    """Build context for the judge's final decision"""
    context = f"QUESTION: {question}\n\n"
    
    if personalization_note:
        context += f"PERSONALIZATION: {personalization_note}\n\n"
    
    context += "INITIAL ANSWERS:\n"
    for reply in agent_replies:
        context += f"[{reply.agent_name}]: {reply.content}\n\n"
    
    context += "DEBATE LOG:\n"
    for turn in debate_log:
        context += f"[{turn.speaker}]: {turn.content}\n\n"
    
    context += "\nNow provide your final synthesized answer with the required format."
    
    return context


def _extract_mentioned_agents(content: str, agent_names: List[str]) -> List[str]:
    """Extract which agents are mentioned in the content"""
    mentioned = []
    content_lower = content.lower()
    
    for name in agent_names:
        if name.lower() in content_lower:
            mentioned.append(name)
    
    return mentioned


# Legacy orchestrator for backward compatibility
class CouncilOrchestrator:
    """Orchestrates multi-agent debates"""
    
    def __init__(self, llm_client: LLMClient, num_agents: int = 3, debate_rounds: int = 2):
        self.llm = llm_client
        self.num_agents = num_agents
        self.debate_rounds = debate_rounds
        self.agents: List[DebateAgent] = []
        self.judge: JudgeAgent = None
        
        self._initialize_agents()
    
    def _initialize_agents(self):
        """Initialize debate agents with different perspectives"""
        perspectives = [
            "analytical and data-driven",
            "creative and intuitive",
            "skeptical and critical",
            "pragmatic and solution-focused",
            "theoretical and research-oriented"
        ]
        
        # Create debate agents
        for i in range(self.num_agents):
            config = AgentConfig(
                agent_id=f"agent_{i+1}",
                role=f"Agent {i+1}",
                perspective=perspectives[i % len(perspectives)],
                temperature=0.7
            )
            self.agents.append(DebateAgent(config, self.llm))
        
        # Create judge agent
        judge_config = AgentConfig(
            agent_id="judge",
            role="Judge",
            perspective="impartial and balanced",
            temperature=0.5
        )
        self.judge = JudgeAgent(judge_config, self.llm)
    
    def run_debate(self, question: str) -> DebateState:
        """
        Run a full debate on the given question
        
        Args:
            question: The question to debate
            
        Returns:
            DebateState with complete debate history and final answer
        """
        state = DebateState(question=question, status="in_progress")
        
        # Run debate rounds
        for round_num in range(self.debate_rounds):
            # Each agent provides their argument
            for agent in self.agents:
                if round_num == 0:
                    # Initial arguments
                    msg = agent.argue(question, state.messages, DEBATE_PROMPT)
                else:
                    # Counter-arguments
                    msg = agent.counter(question, state.messages, COUNTER_PROMPT)
                
                state.messages.append(msg)
        
        # Judge provides final answer
        final_answer, reasoning = self.judge.judge(question, state.messages, JUDGE_PROMPT)
        
        state.final_answer = final_answer
        state.judge_reasoning = reasoning
        state.status = "completed"
        state.completed_at = datetime.now()
        
        return state
    
    def get_debate_summary(self, state: DebateState) -> str:
        """Generate a human-readable summary of the debate"""
        summary = f"Question: {state.question}\n\n"
        summary += f"Debate Messages: {len(state.messages)}\n"
        summary += f"Status: {state.status}\n\n"
        
        if state.final_answer:
            summary += f"Final Answer: {state.final_answer}\n\n"
            summary += f"Judge's Reasoning: {state.judge_reasoning}\n"
        
        return summary
