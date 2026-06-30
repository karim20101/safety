import base64
from openai import OpenAI
from agents import  function_tool
# تهيئة عميل OpenAI (تأكد أن المفتاح موجود في الـ environment)
client = OpenAI()

def encode_image_to_base64(image_path):
    """دالة مساعدة لتحويل الصورة إلى صيغة base64 ليفهمها الـ API"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
        
@function_tool
def analyze_workplace_image(image_path: str) -> str:
    """
    Use this tool ONLY when the user provides an image path or image file. 
    It analyzes the image and returns a detailed textual description of all safety issues and hazards visible.
    """
    try:
        # تحويل الصورة
        base64_image = encode_image_to_base64(image_path)
        
        # مناداة الـ Chat Completions مع ميزة الـ Vision
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": """You are a direct computer vision sensor for an HSE system. Look at the image and output a raw visual description.

                                                    Answer ONLY these points in short bullet points:
                                                    1. Exact task and tool being used (e.g., Grinding with an angle grinder).
                                                    2. PPE present: Specify if they wear a full face shield, safety glasses, hard hat, or gloves (Yes/No for each).
                                                    3. Hazards visible: Is there fire risk, lack of guard, or cluttered area?

                                                    Do not say "I cannot analyze". If you see a person working, describe what they are wearing and doing immediately."""},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error analyzing image: {str(e)}"