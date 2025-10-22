import os
import io
import fitz  # PyMuPDF
import easyocr
from flask import Flask, render_template, request

# --- راه‌حل نهایی برای خطای Permission ---
# این خط به easyocr می‌گوید که تمام فایل‌هایش را در پوشه tmp/ ذخیره کند
os.environ['EASYOCR_MODULE_PATH'] = '/tmp/easyocr/'

# --- مدل‌ها یک بار در ابتدای برنامه بارگذاری می‌شوند ---
print("در حال بارگذاری مدل‌های OCR... لطفاً صبور باشید.")
reader = easyocr.Reader(['fa', 'en'], gpu=False)
print("مدل‌های OCR با موفقیت بارگذاری شدند.")

app = Flask(__name__)

@app.route('/')
def home():
    """صفحه اصلی که فرم آپلود را دارد، نمایش می‌دهد."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """فایل آپلود شده را دریافت کرده، متن آن را استخراج و نتیجه را نمایش می‌دهد."""
    if 'file' not in request.files:
        return "هیچ فایلی در فرم وجود ندارد."
    
    file = request.files['file']
    
    if file.filename == '':
        return "هیچ فایلی انتخاب نشده است."

    full_text = ""
    file_bytes = file.read()

    try:
        if file.filename.lower().endswith('.pdf'):
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_num, page in enumerate(doc):
                pix = page.get_pixmap(dpi=300)
                img_bytes = pix.tobytes("png")
                
                results = reader.readtext(img_bytes)
                page_text = " ".join([text for (bbox, text, prob) in results])
                full_text += f"--- صفحه {page_num + 1} ---\n{page_text}\n\n"
        
        else:
            results = reader.readtext(file_bytes)
            full_text = " ".join([text for (bbox, text, prob) in results])

        if not full_text:
            full_text = "هیچ متنی در فایل پیدا نشد."

    except Exception as e:
        full_text = f"خطایی در پردازش فایل رخ داد: {e}"

    return render_template('results.html', extracted_text=full_text)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=7860)