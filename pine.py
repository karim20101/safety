import os
import tiktoken
from pinecone import Pinecone
from openai import OpenAI
from dotenv import load_dotenv
from pypdf import PdfReader  # المكتبة المخصصة لقراءة الـ PDF

load_dotenv()  # قراءة ملف الـ .env

# 1. إعداد مفاتيح الـ API واختيار الـ Index
PINECONE_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
INDEX_NAME = "test" 

pc = Pinecone(api_key=PINECONE_KEY)
ai = OpenAI(api_key=OPENAI_KEY)
index = pc.Index(INDEX_NAME)

#  tokenizer الخاص بنماذج OpenAI لحساب الـ Tokens بدقة
tokenizer = tiktoken.get_encoding("cl100k_base")

# 2. دالة قراءة الـ PDF وتقطيعه ذكياً بناءً على الـ Tokens والـ Overlap
def split_pdf_file(file_path, chunk_size=1000, chunk_overlap=50):
    """
    تقرأ ملف PDF وتدمج صفحاته، ثم تقسمه بناءً على الـ Tokens 
    مع الحفاظ على تداخل (Overlap) لمنع ضياع السياق بين القطع.
    """
    # قراءة كل نصوص صفحات الـ PDF دمجها
    reader = PdfReader(file_path)
    full_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += text + "\n"
            
    # تحويل النص الكامل إلى قائمة من الـ Tokens
    tokens = tokenizer.encode(full_text)
    
    chunks = []
    # حلقة التقطيع مع الـ Overlap
    # الخطوة (Step) هي: chunk_size - chunk_overlap
    step = chunk_size - chunk_overlap
    for i in range(0, len(tokens), step):
        chunk_tokens = tokens[i : i + chunk_size]
        # إعادة تحويل الـ Tokens إلى نص مفهوم (String)
        chunk_text = tokenizer.decode(chunk_tokens)
        chunks.append(chunk_text)
        
    return chunks

# 🎯 3. اسم الفولدر الذي يحتوي على ملفات الـ PDF
FOLDER_PATH = "RAG" 

all_vectors = []
vector_id_counter = 0

print(f"⏳ جاري قراءة الفولدر المجاور: {FOLDER_PATH}...")

# التأكد من وجود الفولدر لمنع الأخطاء
if not os.path.exists(FOLDER_PATH):
    print(f"❌ الفولدر {FOLDER_PATH} غير موجود! يرجى إنشاؤه أولاً.")
    exit()

# 🔄 اللوب بيلف على الملفات جوه الفولدر
for file_name in os.listdir(FOLDER_PATH):
    if file_name.lower().endswith('.pdf'):  # فحص ملفات الـ PDF
        
        file_path = os.path.join(FOLDER_PATH, file_name)
        print(f"\n📄 جاري معالجة ملف: {file_name}")
        
        # استدعاء الدالة المحدثة (حجم الـ Chunk هنا 400 توكن والتداخل 50 توكن)
        my_chunks = split_pdf_file(file_path, chunk_size=1000, chunk_overlap=100)
        print(f"✅ تم استخراج النصوص والتقطيع إلى {len(my_chunks)} قطعة ذكية.")
        
        if not my_chunks:
            print(f"⚠️ الملف {file_name} فارغ أو ممسوح كصور (Scanned PDF).")
            continue
            
        # تحويل القطع النصية إلى Embeddings
        response = ai.embeddings.create(
            input=my_chunks,
            model="text-embedding-3-small"
        )
        
        # تجهيز البيانات بصيغة مصفوفات Pinecone
        for i, item in enumerate(response.data):
            all_vectors.append({
                "id": f"chunk_{vector_id_counter}", 
                "values": item.embedding,
                "metadata": {
                    "text": my_chunks[i],
                    "source_file": file_name 
                }
            })
            vector_id_counter += 1

# 4. الرفع النهائي لـ Pinecone
if all_vectors:
    print(f"\n🚀 جاري رفع {len(all_vectors)} قطعة إلى Pinecone...")
    index.upsert(vectors=all_vectors)
    print("🎉 مبروك! كل ملفات الـ PDF تم تجهيزها ورفعها بنجاح!")
else:
    print(f"❌ مفيش أي ملفات .pdf صالحة جوه فولدر {FOLDER_PATH}!")