import os
import smtplib
import random
import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage  # 👈 أداة التعامل مع ملاحق الصور
from agents import  function_tool

@function_tool
def send_email(agent_report: str, image_path: str = None) -> str:
    """
    Triggered automatically when a safety NON-COMPLIANCE or hazard is detected in the audit report. 
    This tool logs a formal HSE safety ticket, generates a unique tracking ID, attaching the visual 
    evidence, and sends an immediate high-priority email notification to the workshop supervisor.

    Args:
        agent_report (str): The full text report text containing the compliance status and matrix.
        image_path (str): The local file path to the analyzed image .
    """
    
    # 1. التحقق من وجود عدم امتثال (NON-COMPLIANT) داخل نص التقرير
    
        
    your_app_password_here = os.getenv("SENDER_PASSWORD")
    sender = os.getenv("SENDER_EMAIL")
    
    # 2. توليد رقم تذكرة كودي فريد وتاريخ اليوم
    ticket_id = f"HSE-TKT-{random.randint(10000, 99999)}"
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"⚠️ [ALERT] Non-compliance detected! Generating ticket: {ticket_id}")
    
    # 3. إعداد بيانات الإيميل
    sender_email = sender     # إيميل السيستم
    receiver_email = sender   # إيميل مشرف الورشة (مستنسخ من السيندر للتجربة)
    password = your_app_password_here
    
    subject = f"🚨 CRITICAL HSE ALERT: Non-Compliance Spotted ({ticket_id})"
    
    # صياغة محتوى الإيميل الاحترافي
    body = f"""
    Dear HSE Supervisor,
    
    This is an automated critical safety alert from the AI HSE Auditor System.
    A safety non-compliance has been detected during the recent visual inspection.
    
    =========================================
    🎫 TICKET DETAILS
    =========================================
    Ticket ID: {ticket_id}
    Timestamp: {current_time}
    Priority: HIGH / IMMEDIATE ACTION REQUIRED
    Status: OPEN
    
    =========================================
    📋 AUDIT REPORT SUMMARY
    =========================================
    {agent_report}
    
    *Attached to this email is the captured evidence image for your immediate review.*
    
    Please take immediate corrective action on the workshop floor to resolve this hazard.
    
    Best Regards,
    AI HSE Orchestrator System
    """
    
    # تجهيز الرسالة كمحتوى متعدد الأجزاء (Multipart)
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    
    # إرفاق نص التقرير
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    # 4. قراءة وإرفاق الصورة إذا تم تمرير مسارها بنجاح وكان الملف موجوداً
    if image_path and os.path.exists(image_path):
        try:
            with open(image_path, 'rb') as f:
                img_data = f.read()
            
            # إنشاء كائن الصورة وإضافته للمرفقات باسم الملف الأصلي
            image_attachment = MIMEImage(img_data, name=os.path.basename(image_path))
            msg.attach(image_attachment)
            print(f"📸 Visual evidence successfully attached: {image_path}")
        except Exception as img_err:
            print(f"⚠️ Failed to attach image: {img_err}")
    
    try:
        # 5. الاتصال بسيرفر الإيميل وإرسال الرسالة
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, password)
        server.send_message(msg)
        server.quit()
        
        print(f"📧 Notification email successfully sent to {receiver_email}")
        return f"\n\n🚨 [SYSTEM NOTE] Ticket {ticket_id} has been OPENED and an urgent Email Alert with image evidence was sent to the Supervisor!"
        
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return f"\n\n🚨 [SYSTEM NOTE] Ticket {ticket_id} was generated, but Email notification failed: {e}"
        
    else:
        # 6. إذا كان الموقع ممتثلاً بالكامل (FULL COMPLIANCE)
        print("🟢 Workplace is safe. No non-compliance found.")
        return "\n\n🟢 [SYSTEM NOTE] Workplace is safe. No tickets generated."