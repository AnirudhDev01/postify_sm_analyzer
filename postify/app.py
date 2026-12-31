import gradio as gr
import os
from postify.pipeline import analyze_post

SAMPLE_POSTS = [
    "We are excited to announce that our students are placed in IT industry. Contact to join us now!",
    "Honest question for everyone: are you a morning coffee person or an evening chai person? Drop your answer below!",
    "This year is such a blast! Love you fam",
    "How to look good in every photo? Save this for your next picture!",
    "The new Siri AI is here. It answers your questions and helps you get things done while protecting your privacy."
]

def run_ui(post_text: str, use_cache: bool):
    res = analyze_post(post_text, use_cache=use_cache)
    if res["status"] == "blocked":
        return "BLOCKED", "BLOCKED", "BLOCKED", res["error"], "No", f"{res['latency_ms']} ms"
    return (
        res["tone"],
        res["intent"],
        res["communication_style"],
        res["summary"],
        "Yes (Redis Hit)" if res["cache_hit"] else "No (Fresh LLM Call)",
        f"{res['latency_ms']} ms",
    )

with gr.Blocks(title="Postify — Social Media Post Analyzer") as demo:
    gr.Markdown("# Postify — Social Media Post Analyzer")
    gr.Markdown("Parallel LangChain analysis with **Guardrails**, **Redis Caching**, and **Langfuse Tracing**.")

    with gr.Row():
        with gr.Column(scale=2):
            post_input = gr.Textbox(
                label="Social Media Post",
                placeholder="Paste your social media post here...",
                lines=5,
            )
            use_cache = gr.Checkbox(label="Enable Redis Cache", value=True)
            analyze_btn = gr.Button("Analyze Post", variant="primary")
            gr.Examples(examples=[[p] for p in SAMPLE_POSTS], inputs=[post_input])

        with gr.Column(scale=2):
            tone_out = gr.Textbox(label="Tone")
            intent_out = gr.Textbox(label="Intent")
            style_out = gr.Textbox(label="Communication Style")
            summary_out = gr.Textbox(label="Factual Summary", lines=3)
            with gr.Row():
                cache_out = gr.Textbox(label="Cache Hit")
                latency_out = gr.Textbox(label="Latency")

    analyze_btn.click(
        fn=run_ui,
        inputs=[post_input, use_cache],
        outputs=[tone_out, intent_out, style_out, summary_out, cache_out, latency_out],
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)