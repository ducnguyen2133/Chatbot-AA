import os
import google.generativeai as genai

# Set GEMINI_API_KEY in the environment before running this script.
key = os.environ.get("GEMINI_API_KEY")
if not key:
    raise SystemExit("Set GEMINI_API_KEY to run this test script.")

genai.configure(api_key=key)
model = genai.GenerativeModel("gemini-1.5-pro")
response = model.generate_content(
    "Bạn là chatbot nên hãy vào trang https://diemthi.tuyensinh247.com/de-an-tuyen-sinh/dai-hoc-cong-nghe-thong-tin-va-truyen-thong-thai-nguyen-DTC.html#thong-tin-chinh "
    "rồi trả lời người dùng câu hỏi Với mức điểm thi THPT 21.0đ điểm, em có thể xét tuyển ngành nào?"
)
print(response.text)
