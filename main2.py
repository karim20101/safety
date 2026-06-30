import gradio as gr
import asyncio
from main_agent import main_ag
from agents import Runner

# 🎨 ستايل CSS احترافي بالكامل لتحويل الواجهة لوكيل سلامة متطور
custom_css = """
/* ضبط الخلفية العامة والخطوط */
.gradio-container {
    background-color: #0f172a !important; /* خلفية داكنة فاخرة */
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif !important;
}

/* تظبيط الهيدر والعناوين */
.header-title {
    text-align: center;
    color: #f8fafc;
    margin-bottom: 5px;
    font-weight: 800;
}
.header-subtitle {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 25px;
}

/* ستايل الشات بوت */
.chatbot-container {
    border: 1px solid #334155 !important;
    border-radius: 16px !important;
    background-color: #1e293b !important;
    overflow: hidden;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
}

/* ستايل صندوق الإدخال */
.input-container {
    border: 1px solid #334155 !important;
    border-radius: 12px !important;
    background-color: #1e293b !important;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
}

/* أنميشن الدائرة اللي بتلف (Spinner) */
.loader {
    border: 3px solid #334155;
    border-radius: 50%;
    border-top: 3px solid #38bdf8; /* لون أزرق مضيء */
    width: 20px;
    height: 20px;
    animation: spin 1s linear infinite;
    display: inline-block;
    vertical-align: middle;
    margin-right: 12px;
}
@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* تنسيق رسالة التحميل جوه الشات */
.loading-text {
    color: #38bdf8;
    font-weight: 500;
}
"""

async def process_safety_stream(user_input, history):
    text_query = user_input.get("text", "")
    files = user_input.get("files", [])
    image_path = files[0] if files else None
    
    # 1️⃣ إضافة رسالة المستخدم أولاً
    user_message = ""
    if image_path:
        user_message += f'<img src="file={image_path}" style="max-width: 250px; border-radius: 8px; margin-bottom: 8px;">'
    if text_query.strip():
        user_message += f"\n<p>{text_query}</p>"
        
    if user_message.strip():
        history.append({"role": "user", "content": user_message})
        yield history

    if not text_query.strip() and not image_path:
        history.append({"role": "assistant", "content": "⚠️ Please provide an image or write a text query."})
        yield history
        return

    final_prompt = f"Image Path: {image_path}\nUser Query: {text_query}" if image_path else text_query

    # 2️⃣ إضافة رسالة الانتظار (اللودر) في عنصر منفصل تماماً
# 🌟 Updated to 100% English Loader Message
    history.append({
        "role": "assistant", 
        "content": '<div class="loader"></div> <span class="loading-text">AI Agent is thinking and analyzing data, please wait...</span>'
    })
    yield history

    # 3️⃣ استدعاء الأيجنت
    try:
        response = await Runner.run(main_ag, [{"role": "user", "content": final_prompt}])
        output_text = response.final_output if hasattr(response, 'final_output') else str(response)
        
        # 🌟 التصليح السحري هنا: 
        # بدل ما نعدل على الـ index القديم ونلغبط الدنيا، هنمسح رسالة اللودر الأخيرة ونحط الرد النهائي مكانه بالظبط
        history.pop() # بنشيل ديف اللودر خالص من الشات
        
        # بنضيف الرد النهائي النظيف كرسالة جديدة تماماً ومستقلة
        history.append({"role": "assistant", "content": output_text})
        yield history
        
    except Exception as e:
        history.pop() # بنشيل اللودر حتى في حالة الأيرور
        history.append({"role": "assistant", "content": f"🛑 Error during agent execution: {str(e)}"})
        yield history
        
def clear_input():
    return gr.update(value={"text": "", "files": []})

# --- بناء الواجهة الأنيقة ---
with gr.Blocks(css=custom_css, theme=gr.themes.Default()) as demo:
    
    # قسم العنوان الرئيسي
    gr.HTML("""
        <div style="margin-top: 20px;">
            <h1 class="header-title">🛡️ SAFETY AUDIT AI DASHBOARD</h1>
            <p class="header-subtitle">Advanced Multi-Agent System for HSE Compliance & Hazard Detection</p>
        </div>
    """)
    
    # واجهة العرض المركزية (Centered Layout)
    with gr.Row():
        with gr.Column(elem_id="center-col", scale=1):
            
            # الشات بوت واخد الستايل الجديد
            chatbot = gr.Chatbot(
                label="HSE Audit Logs & Final Report", 
                type="messages",
                elem_classes=["chatbot-container"],
                avatar_images=(None, "https://api.dicebear.com/7.x/bottts/svg?seed=HSE&backgroundColor=38bdf8")
            )
            
            # صندوق الإدخال تحت الشات مباشرة
            input_box = gr.MultimodalTextbox(
                file_types=["image"],
                placeholder="📷 Upload site photo and type safety query here... Then press Enter",
                show_label=False,
                lines=3,
                elem_classes=["input-container"]
            )

    # تشغيل السلسلة: إرسال الـ Stream ثم مسح التكست بوكس فوراً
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