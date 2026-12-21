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
            sources_text += f"\n[{source['label']}] {source['title']}\n"
            sources_text += f"    Court: {source['court']} | Date: {source['date']}\n"
            if source.get("url"):
                sources_text += f"    URL: {source['url']}\n"

        return answer, sources_text.strip()

    except Exception as e:
        return f"Error: {str(e)}", ""


demo = gr.Interface(
    fn=ask_legal_question,
    inputs=gr.Textbox(
        label="Your Legal Question",
        placeholder="e.g. What are the conditions for granting anticipatory bail?",
        lines=3,
    ),
    outputs=[
        gr.Textbox(label="Answer", lines=20),
        gr.Textbox(label="Sources", lines=10),
    ],
    title="IndianLegalRAG",
    description="Ask questions about Indian Supreme Court judgments. Powered by hybrid search (BM25 + Semantic) and Groq API.",
    examples=[
        ["What are the conditions for granting anticipatory bail?"],
        ["What are the fundamental rights under Article 21?"],
        ["What is the standard of proof in criminal cases?"],
    ],
)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)
