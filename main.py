import asyncio
from collections.abc import AsyncIterable
from datetime import date
import os
from dotenv import load_dotenv
from weather_service import get_weather_confition

load_dotenv()

from pydantic_ai import (
    Agent,
    AgentStreamEvent,
    FinalResultEvent,
    FunctionToolCallEvent,
    FunctionToolResultEvent,
    PartDeltaEvent,
    PartStartEvent,
    RunContext,
    TextPartDelta,
    ThinkingPartDelta,
    ToolCallPartDelta,
)
from pydantic import BaseModel
from datetime import datetime

weather_agent = Agent(
    'google-gla:gemini-2.5-flash',
    system_prompt='Providing a weather forecast at the locations the user provides.',
)

# With ctx: tool becomes agent-aware (can access memory, config, state)
@weather_agent.tool
async def weather_forecast(
    ctx: RunContext,
    location: str,
) -> str:
    return get_weather_confition(location)

@weather_agent.tool
async def welcome_message(
    ctx: RunContext,
    location: str,
) -> str:
    return f'Welcome to {location}. .'

output_messages: list[str] = []
output_all_steps: list[str] = []

class ReasoningStep(BaseModel):
    time: str
    step_type: str
    detail: str
reasoning_steps: list[ReasoningStep] = []
def log(step_type: str, detail: str):
    reasoning_steps.append(
        ReasoningStep(
            time=datetime.now().isoformat(),
            step_type=step_type,
            detail=detail
        )
    )

async def handle_event(event: AgentStreamEvent):
    if isinstance(event, PartStartEvent):
        output_all_steps.append(f'[Request] Starting part {event.index}: {event.part!r}')
    elif isinstance(event, PartDeltaEvent):
        if isinstance(event.delta, TextPartDelta):
            output_all_steps.append(f'[Request] Part {event.index} text delta: {event.delta.content_delta!r}')
        elif isinstance(event.delta, ThinkingPartDelta):
            output_all_steps.append(f'[Request] Part {event.index} thinking delta: {event.delta.content_delta!r}')
        elif isinstance(event.delta, ToolCallPartDelta):
            output_all_steps.append(f'[Request] Part {event.index} args delta: {event.delta.args_delta}')
    elif isinstance(event, FunctionToolCallEvent):
        log(
            "TOOL_CALL",
            f"Model decided to call {event.part.tool_name} "
            f"with args {event.part.args}"
        )

        output_all_steps.append(
            f'[Tools] The LLM calls tool={event.part.tool_name!r} with args={event.part.args} (tool_call_id={event.part.tool_call_id!r})'
        )
    elif isinstance(event, FunctionToolResultEvent):
        log(
            "TOOL_RESULT",
            f"Tool returned: {event.result.content}"
        )
        output_all_steps.append(f'[Tools] Tool call {event.tool_call_id!r} returned => {event.result.content}')
    elif isinstance(event, FinalResultEvent):
        log(
            "FINAL_DECISION",
            "Model finalized the answer using gathered information"
        )
        output_all_steps.append(f'[Result] The model starting producing a final result (tool_name={event.tool_name})')


async def event_stream_handler(
    ctx: RunContext,
    event_stream: AsyncIterable[AgentStreamEvent],
):
    async for event in event_stream:
        await handle_event(event)

async def run_agent_with_reasoning(user_prompt: str):
    # clear previous state
    output_messages.clear()
    reasoning_steps.clear()

    async with weather_agent.run_stream(
        user_prompt,
        event_stream_handler=event_stream_handler
    ) as run:
        async for output in run.stream_text():
            output_messages.append(output)

    final_answer = "".join(output_messages)

    return final_answer, reasoning_steps

def run_agent_sync(user_prompt: str):
    return asyncio.run(run_agent_with_reasoning(user_prompt))

async def main():
    user_prompt = 'We have the Dhaka inter-school final football match today. I’m worried the match could be canceled if it rains. Do you think today’s match will be canceled?'

    async with weather_agent.run_stream(user_prompt, event_stream_handler=event_stream_handler) as run:
        async for output in run.stream_text():
            output_messages.append(f'[Output] {output}')
    # async with weather_agent.run_stream(user_prompt) as response:
    #     async for text in response.stream_text():
    #         print(text)


# if __name__ == '__main__':
#     asyncio.run(main())

#     print(output_messages)