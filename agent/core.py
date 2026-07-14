"""The agent loop: call the model, run any tools it requests, feed results back,
repeat until the model produces a final answer (or we hit the step cap)."""
from __future__ import annotations

from dataclasses import dataclass, field

import anthropic

from . import config
from .tools import TOOL_SCHEMAS, run_tool


@dataclass
class AgentResult:
    answer: str
    steps: list[str] = field(default_factory=list)  # human-readable trace of tool calls


def run_agent(user_message: str) -> AgentResult:
    """Run a single-turn agentic loop over `user_message`."""
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    messages = [{"role": "user", "content": user_message}]
    trace: list[str] = []

    for _ in range(config.MAX_STEPS):
        response = client.messages.create(
            model=config.MODEL,
            max_tokens=config.MAX_TOKENS,
            system=config.SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text")
            return AgentResult(answer=text.strip(), steps=trace)

        # Model asked to call one or more tools — execute them and loop.
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input)
                trace.append(f"{block.name}({block.input}) -> {output[:80]}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": output,
                    }
                )
        messages.append({"role": "user", "content": tool_results})

    return AgentResult(answer="Stopped: reached the maximum number of steps.", steps=trace)
