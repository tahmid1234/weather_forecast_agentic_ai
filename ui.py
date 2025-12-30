import gradio as gr
from main import weather_agent,run_agent_sync
import asyncio


def on_submit(user_prompt):
    answer, reasoning = run_agent_sync(user_prompt)

    reasoning_text = "\n".join(
        f"{step.time} | {step.step_type}: {step.detail}"
        for step in reasoning
    )

    return answer, reasoning_text



async def stream_agent(user_prompt):
    messages = []

    async with weather_agent.run_stream(user_prompt) as response:
        async for text in response.stream_text():
            print(text)
            messages.append(text)
            yield "\n".join(messages)

def run_agent(user_prompt):
    return stream_agent(user_prompt)  # ✅ return async generator directly

with gr.Blocks() as demo:
    gr.Markdown("## 🌦️ Smart Weather Forecasting")

    with gr.Row():
        user_input = gr.Textbox(
            label="Your Question",
            placeholder="Will today's match be canceled due to rain?"
        )

    submit_btn = gr.Button("Analyze")

    with gr.Row():
        output_box = gr.Textbox(
            label="Final Answer",
            lines=5
        )

    with gr.Accordion("🔍 Reasoning Steps (Tools & Decisions)", open=False):
        reasoning_box = gr.Textbox(
            lines=10,
            label="Agent Reasoning Log"
        )

    submit_btn.click(
        on_submit,
        inputs=user_input,
        outputs=[output_box, reasoning_box]
    )

demo.launch()