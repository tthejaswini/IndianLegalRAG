import os
import gradio as gr
from legalrag.generation.answer_generator import generate_answer


def ask_legal_question(question):
    if not question.strip():
        return "Please enter a legal question.", ""

    try:
        result = generate_answer(question)
        answer = result["answer"]

        sources_text = ""
        for source in result.get("sources", []):
            sources_text += f"[{source['label']}] {source['title']}\n"
            sources_text += f"      Court : {source['court']}\n"
            sources_text += f"      Date  : {source['date']}\n"
            if source.get("url"):
                sources_text += f"      URL   : {source['url']}\n"
            sources_text += "\n"

        return answer, sources_text.strip()

    except Exception as e:
        return f"Error: {str(e)}", ""


css = """
#title {
    text-align: center;
    font-size: 2rem;
    font-weight: 700;
    color: #f97316;
    margin-bottom: 0.2rem;
}
#subtitle {
    text-align: center;
    color: #9ca3af;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}
footer { display: none !important; }
.built-with { display: none !important; }
.show-api { display: none !important; }
"""

with gr.Blocks(
    theme=gr.themes.Base(
        primary_hue="orange",
        neutral_hue="zinc",
    ),
    css=css,
    title="IndianLegalRAG",
) as demo:

    gr.HTML("<div id='title'>⚖️ IndianLegalRAG</div>")
    gr.HTML("<div id='subtitle'>Ask questions about Indian Supreme Court judgments · Powered by Hybrid Search (BM25 + Semantic) + Groq AI</div>")

    question = gr.Textbox(
        label="Your Legal Question",
        placeholder="e.g. What are the conditions for granting anticipatory bail?",
        lines=3,
    )

    gr.Examples(
        examples=[
            ["What are the conditions for granting anticipatory bail?"],
            ["What are the fundamental rights under Article 21?"],
            ["What is the standard of proof in criminal cases?"],
            ["When can bail be cancelled after it is granted?"],
            ["What is the PMLA and how does it apply to bail?"],
        ],
        inputs=question,
        label="Example Questions",
    )

    with gr.Row():
        clear_btn = gr.Button("Clear", variant="secondary")
        submit_btn = gr.Button("Ask →", variant="primary", scale=2)

    answer = gr.Textbox(
        label="Answer",
        lines=15,
        interactive=False,
    )

    sources = gr.Textbox(
        label="Sources (Supreme Court Judgments)",
        lines=6,
        interactive=False,
    )

    gr.HTML("""
    <div style='text-align:center; color:#6b7280; font-size:0.8rem; margin-top:1rem;'>
        86 Indian Supreme Court judgments · 2,360 chunks indexed ·
        <a href='https://github.com/tthejaswini/IndianLegalRAG' style='color:#f97316;'>GitHub</a>
    </div>
    """)

    submit_btn.click(fn=ask_legal_question, inputs=question, outputs=[answer, sources])
    clear_btn.click(fn=lambda: ("", "", ""), outputs=[question, answer, sources])
    question.submit(fn=ask_legal_question, inputs=question, outputs=[answer, sources])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port, show_api=False)
