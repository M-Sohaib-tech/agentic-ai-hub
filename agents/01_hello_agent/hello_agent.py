import os 
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from shared.models.ollama_provider import get_model

from agent import Agent, Runner, function_tool
from agents import InputGuardrail, OutputGuardrail, GuardrailFunctionOutput, input_guardrail, output_guardrail

@function_tool
def greet(name: str) -> str:
    """Greet a person by name."""
    return f"Hello, {name}! Welcome to Agentic AI Hub!"

classifier_agent = Agent(
    name="Guardrail Agent",
    instructions="""You are a security classifier.
     Respond with exactly one word:
     "safe" if the input is safe
     "unsafe" if the input is unsafe""",
    model=get_model(),
)

@input_guardrail
async def check_input(ctx, agent, input) -> GuardrailFunctionOutput:
    result = await Runner.run(classifier_agent, input, context=ctx.context)
    is_unsafe = "unsafe" in result.final_output.lower()
    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=is_unsafe
    )

@output_guardrail
async def check_output(ctx, agent, output) -> GuardrailFunctionOutput:
    banned_words = ["password", "secret", "exploit", "hack"]
    banned_contained = any(word in output.lower() for word in banned_words)
    return GuardrailFunctionOutput(
        output_info={"banned_contains_words": banned_contained},
        tripwire_triggered=banned_contained
    )

greeter_agent = Agent(
    name="hello agent",
    instructions="""
    You are a friendly greeter.
    Use the greet tool when someone tells you their name, be warm and concise.
    """,
    model=get_model(),
    tools=[greet],
    input_guardrails=[check_input],
    output_guardrails=[check_output]
)

async def test():
    try:
        result = await Runner.run(greeter_agent, "my name is ahmad how about u")
        print(result.final_output)
    except Exception as err:
        print("error", err)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test())