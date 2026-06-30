import gradio as gr
import asyncio
from main_agent import main_ag
from agents import Runner

# 🎨 كود CSS المخصص للدائرة المتحركة
custom_css = """
.loader {
    border: 3px solid #f3f3f3;
    border-radius: 50%;
    border-top: 3px solid #3498db;
    width: 18px;
    height: 18px;
    -webkit-animation: spin 1s linear infinite;
    animation: spin 1s linear infinite;
    display: inline-block;
    vertical-align: middle;
    margin-right: 10px;
}
@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
"""

async def process_safety_stream(user_input, history):
    text_query = user_input.get("text", "")
    files = user_input.get("files", [])
    image_path = files[0] if files else None
    
    user_message = ""
    if image_path:
        user_message += f"📸 [Uploaded Image: {image_path}]\n"
    user_message += text_query
    
    if user_message.strip():
        history.append({"role": "user", "content": user_message})
        yield history
    
    if not text_query.strip() and not image_path:
        history.append({"role": "assistant", "content": "⚠️ Please provide an image or write a text query."})
        yield history
        return

    if image_path:
        final_prompt = f"Image Path: {image_path}\nUser Query: {text_query}"
    else:
        final_prompt = text_query

    # حقن الدائرة المتحركة
    history.append({
        "role": "assistant", 
        "content": '<div class="loader"></div> <span>AI Agent بيفكر ويحلل البيانات حالياً، لحظة واحدة...</span>'
    })
    yield history

    try:
        response = await Runner.run(main_ag, [{"role": "user", "content": final_prompt}])
        output_text = response.final_output if hasattr(response, 'final_output') else str(response)
        
        history[-1]["content"] = output_text
        yield history
        
    except Exception as e:
        history[-1]["content"] = f"🛑 Error during agent execution: {str(e)}"
        yield history

# دالة لتصفير التكست بوكس بعد الإرسال
def clear_input():
    return gr.update(value={"text": "", "files": []})

# --- بناء الواجهة ---
with gr.Blocks(css=custom_css, theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🛠️ Smart HSE & Compliance Assistant")
    
    chatbot = gr.Chatbot(
        label="HSE Audit Logs & Final Report", 
        type="messages",
        avatar_images=(None, "https://api.dicebear.com/7.x/bottts/svg?seed=HSE")
    )
    
    input_box = gr.MultimodalTextbox(
        file_types=["image"],
        placeholder="Upload image 📷 and type your query here... Then press Enter",
        show_label=False,
        lines=3
    )

    # 🌟 الربط السحري: بيشغل الـ Stream الأول، وبعدها (.then) بيمسح صندوق الإدخال فوراً
    input_box.submit(
        fn=process_safety_stream,
        inputs=[input_box, chatbot],
        outputs=[chatbot]
    ).then(
        fn=clear_input,
        inputs=None,
        outputs=[input_box]
    )

if __name__ == "__main__":
    demo.launch(share=False)