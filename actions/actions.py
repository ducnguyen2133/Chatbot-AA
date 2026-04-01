import os
import json
import sqlite3
import pandas as pd
import unidecode
import re
import random
from rasa_sdk import Action
from rasa_sdk.events import SlotSet
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.interfaces import Tracker
import google.generativeai as genai

_gemini_model = None


def _gemini():
    """Configured Gemini model, or None if GEMINI_API_KEY is not set."""
    global _gemini_model
    if _gemini_model is not None:
        return _gemini_model
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    genai.configure(api_key=key)
    _gemini_model = genai.GenerativeModel("gemini-1.5-pro")
    return _gemini_model

# Đường dẫn database và mapping.json
DB_PATH = "data/data_crawl.db"
MAPPING_PATH = "data/mapping.json"

# Load mapping.json khi khởi động
MAPPING = {}
if os.path.exists(MAPPING_PATH):
    with open(MAPPING_PATH, "r", encoding="utf-8") as file:
        MAPPING = json.load(file)

class BaseMajorAction(Action):
    def name(self):
        return "base_major_action"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain):
        user_message = tracker.latest_message.get("text", "").lower().strip()
        major_name = self.extract_major_from_text(user_message)

        # Nếu không tìm được ngành => gọi LLM trả lời
        if not major_name:
            llm_response = self.call_gemini(user_message)
            dispatcher.utter_message(llm_response)
            return [SlotSet("major_name", None)]

        normalized_major = self.normalize_text(major_name)
        corrected_major = self.map_major_name(normalized_major)

        # Nếu alias không khớp => gọi LLM
        if not corrected_major:
            llm_response = self.call_gemini(user_message)
            dispatcher.utter_message(llm_response)
            return [SlotSet("major_name", None)]

        # Truy vấn DB (hàm query_database() sẽ được lớp con override)
        result = self.query_database(corrected_major)

        # Nếu không có kết quả => gọi LLM
        if not result:
            llm_response = self.call_gemini(user_message)
            dispatcher.utter_message(llm_response)
            return [SlotSet("major_name", None)]

        # Hàm get_response() cũng được lớp con override
        response_text = self.get_response(corrected_major, result)

        # Tự động tạo câu hỏi tiếp theo
        follow_up_question = self.generate_follow_up(response_text)
        dispatcher.utter_message(f"{response_text}\n\n{follow_up_question}")

        return [SlotSet("major_name", None)]

    # ------------------------------------------------------------------------
    # Các hàm dưới đây tái sử dụng cho mọi Action con, 
    # hoặc được override nếu cần.
    # ------------------------------------------------------------------------

    def extract_major_from_text(self, text: str):
        matched_majors = []
        for major, data in MAPPING.items():
            for alias in data["aliases"]:
                if alias.lower().strip() in text:
                    matched_majors.append((data["major_name"], len(data["major_name"])))

        if matched_majors:
            # Lấy ngành có độ dài tên lớn nhất (tránh trùng lặp)
            best_match = max(matched_majors, key=lambda x: x[1])[0]
            return best_match
        return None

    def normalize_text(self, text):
        text = text.lower().strip()
        text = unidecode.unidecode(text)
        text = ''.join(e for e in text if e.isalnum() or e.isspace())
        return text

    def map_major_name(self, user_input):
        for major, data in MAPPING.items():
            alias_list = [self.normalize_text(alias) for alias in data["aliases"]]
            if user_input in alias_list:
                return data["major_name"]
        return None

    def generate_follow_up(self, last_response):
        """Gọi Gemini để tạo câu hỏi tiếp theo dựa trên phản hồi vừa gửi cho user."""
        prompt = f"""Bạn là chatbot tư vấn tuyển sinh năm 2025. Đây là phản hồi cho người dùng:
        "{last_response}"
        những hãy đặt một câu hỏi tiếp theo, ngắn gọn như về mã ngành, điểm thi, cơ hội nghề nghiệp, học phí, tổ hợp môn, chỉ tiêu tuyển sinh, thông tin website chi tiết về ngành để gợi ý cho người dùng tiếp tục cuộc trò chuyện."""

        m = _gemini()
        if not m:
            return "Bạn có muốn biết thêm thông tin gì không?"
        try:
            response = m.generate_content(prompt)
            return response.text.strip() if response and response.text else "Bạn có muốn biết thêm thông tin gì không?"
        except Exception as e:
            return "Bạn có muốn biết thêm thông tin gì không?"

    def call_gemini(self, user_message):
        prompt = (
            "Bạn là chatbot tư vấn tuyển sinh Trường Đại học Công Nghệ Thông Tin và "
            "Truyền Thông Thái Nguyên năm 2025. Khi trả lời, hãy trình bày ngắn gọn, "
            "khoa học và đi thẳng vào nội dung chính, không cần chào hỏi. "
            f"Câu hỏi sau: {user_message} "
            "và Hãy đặt một câu hỏi tiếp theo hợp lý để gợi ý cho người dùng tiếp tục cuộc trò chuyện."
        )
        m = _gemini()
        if not m:
            return "Xin lỗi, tôi chưa có thông tin cho câu hỏi này."
        try:
            response = m.generate_content(prompt)
            return response.text if response else "Xin lỗi, tôi chưa có thông tin cho câu hỏi này."
        except Exception as e:
            print(f"Lỗi khi gọi Gemini: {e}")
            return "Xin lỗi, tôi không thể trả lời câu hỏi này ngay bây giờ."

    # Mặc định đặt pass, để lớp con override
    def query_database(self, major_name):
        pass

    def get_response(self, major_name, result):
        pass


# ------------------------------------------------------------------
# 1. Truy vấn course code
# ------------------------------------------------------------------
class ActionAskMajorCourseCode(BaseMajorAction):
    def name(self):
        return "action_ask_major_course_code"

    # Override hàm này để truy vấn DB theo ngành
    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT course_code FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    # Override hàm này để trả về nội dung tùy biến (mã ngành)
    def get_response(self, major_name, result):
        return f"Mã ngành của ngành {major_name} là {result}."


#2 Truy vấn major name
class ActionAskMajorName(BaseMajorAction):
    def name(self):
        return "action_ask_major_name"
    
    def run(self, dispatcher, tracker, domain):
        # Lấy tin nhắn của người dùng (không cần dùng đến để trích xuất ngành vì intent này chỉ liệt kê ngành)
        user_message = tracker.latest_message.get("text", "").strip()
        
        # Truy vấn toàn bộ danh sách ngành từ database
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT major_name FROM data")
            rows = cursor.fetchall()
        
        if rows:
            # Chuyển đổi kết quả truy vấn thành danh sách các ngành
            major_list = [row[0] for row in rows]
            # Chọn ngẫu nhiên 5 ngành (hoặc toàn bộ nếu ít hơn 5)
            sample_count = min(5, len(major_list))
            random_majors = random.sample(major_list, sample_count)
            formatted_response = "\n".join(f"{i+1}. {major}" for i, major in enumerate(random_majors))
            response_text = f"Các ngành của trường hiện có:\n{formatted_response}"
            
            # Tạo câu hỏi follow-up bằng Gemini (sử dụng hàm generate_follow_up của BaseMajorAction)
            follow_up_question = self.generate_follow_up(response_text)
            dispatcher.utter_message(f"{response_text}\n\n{follow_up_question}")
        else:
            dispatcher.utter_message("Xin lỗi, hiện chưa có thông tin về các ngành của trường.")
        
        # Reset slot nếu cần
        return [SlotSet("major_name", None)]
    
#3 Truy vấn industry group
class ActionAskMajorIndustryGroup(BaseMajorAction):
    def name(self):
        return "action_ask_major_industry_group"

    def run(self, dispatcher, tracker, domain):
        user_message = tracker.latest_message.get("text", "").strip()
        
        # Truy vấn toàn bộ các nhóm ngành từ database
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT industry_group FROM data")
            groups = cursor.fetchall()
        
        if groups:
            response_lines = []
            # Duyệt từng nhóm ngành để lấy danh sách ngành thuộc nhóm đó
            for i, group in enumerate(groups):
                group_name = group[0]
                # Truy vấn các ngành thuộc nhóm này
                with sqlite3.connect(DB_PATH) as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT DISTINCT major_name FROM data WHERE industry_group = ?", (group_name,))
                    majors = cursor.fetchall()
                majors_list = [m[0] for m in majors]
                if majors_list:
                    majors_text = ", ".join(majors_list)
                else:
                    majors_text = "Không có ngành nào"
                response_lines.append(f"{i+1}. {group_name}:\n   {majors_text}")
            
            formatted_response = "\n\n".join(response_lines)
            response_text = f"Các nhóm ngành của trường bao gồm:\n\n{formatted_response}"
            follow_up = self.generate_follow_up(response_text)
            dispatcher.utter_message(f"{response_text}\n\n{follow_up}")
        else:
            # Nếu không có dữ liệu, dùng fallback từ Gemini
            llm_response = self.call_gemini(user_message)
            dispatcher.utter_message(llm_response)
        
        return [SlotSet("industry_group", None)]
    
#4 Truy vấn major info (unpass)
class ActionAskMajorInfo(BaseMajorAction):
    def name(self):
        return "action_ask_major_info"

    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT major_info FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None 
    def get_response(self, major_name, result):
        return f"Một số thông tin về ngành {major_name} là {result}."

    
#5 Truy vấn type edu (pass)
class ActionAskMajorTypeEdu(BaseMajorAction):
    def name(self):
        return "action_ask_major_type_edu"
    
    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT type_edu FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None   
    def get_response(self, major_name, result):
        return f"Hệ đào tạo của ngành {major_name} là {result}."
    
#6 Truy vấn point transcript
class ActionAskMajorPointTranscript(BaseMajorAction):
    def name(self):
        return "action_ask_major_point_transcript"

    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT point_transcript FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Ngành {major_name} có điểm xét học bạ là: {result} điểm."
 
#6 Truy vấn point 
class ActionAskMajorPoint(BaseMajorAction):
    def name(self):
        return "action_ask_major_point"

    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT point FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Ngành {major_name} có điểm chuẩn xét theo thi THPT là: {result} điểm."

    
#7 Truy vấn career
class ActionAskMajorCareer(BaseMajorAction):
    def name(self):
        return "action_ask_major_career"

    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT career FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Cơ hội nghề nghiệp cho ngành {major_name}: {result}."

    
#8 Truy vấn tuition
class ActionAskMajorTuition(BaseMajorAction):
    def name(self):
        return "action_ask_major_tuition"

    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT tuition FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Ngành {major_name} có học phí là {result} đồng/năm."

#9 Truy vấn subject_group
class ActionAskMajorSubjectGroup(BaseMajorAction):
    def name(self):
        return "action_ask_major_subject_group"
    
    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT subject_group FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Tổ hợp môn của ngành {major_name} là: {result}."


#10 Truy vấn criteria
class ActionAskMajorCriteria(BaseMajorAction):
    def name(self):
        return "action_ask_major_criteria"
    
    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT criteria FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Chỉ tiêu tuyển sinh ngành {major_name} là: {result}."

#11 Truy vấn link major
class ActionAskMajorLinkMajor(BaseMajorAction):
    def name(self):
        return "action_ask_major_link_major"
    
    def query_database(self, major_name):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT link_major FROM data WHERE major_name = ?", (major_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    def get_response(self, major_name, result):
        return f"Thông tin website chi tiết về ngành {major_name} chi tiết: {result}."

#12 Truy vấn major name list by subject group
class ActionAskMajorNameListBySubjectGroup(Action):
    def name(self):
        return "action_ask_major_name_list_by_subject_group"
    
    def extract_subject_group(self, user_message: str):
        # Tìm khối xét tuyển (A00, C01, C14, D01) trong câu người dùng
        pattern = r"\b(A00|C01|C14|D01)\b"
        match = re.search(pattern, user_message, re.IGNORECASE)
        return match.group().upper() if match else None
    
    def run(self, dispatcher: CollectingDispatcher, tracker, domain):
        user_message = tracker.latest_message.get("text", "").strip()
        # Lấy khối từ slot hoặc trích xuất từ tin nhắn
        subject_group = tracker.get_slot("user_subject_group") or self.extract_subject_group(user_message)
        
        # Nếu không tìm thấy khối thì trả lời fallback (ví dụ gọi LLM hoặc thông báo lỗi)
        if not subject_group:
            prompt = (
                "Bạn là chatbot tư vấn tuyển sinh Trường Đại học Công Nghệ Thông Tin và Truyền Thông Thái Nguyên năm 2025. "
                "Khi trả lời, hãy trình bày ngắn gọn, khoa học và đi thẳng vào nội dung chính, không cần chào hỏi. "
                f"Câu hỏi sau: '{user_message}' "
                "và hãy đặt một câu hỏi tiếp theo hợp lý, ngắn gọn để gợi ý cho người dùng tiếp tục cuộc trò chuyện."
            )
            m = _gemini()
            if not m:
                llm_reply = "Xin lỗi, tôi không thể tìm thấy thông tin về khối xét tuyển này."
            else:
                try:
                    response = m.generate_content(prompt)
                    llm_reply = response.text if response and response.text else "Xin lỗi, tôi không thể tìm thấy thông tin về khối xét tuyển này."
                except Exception:
                    llm_reply = "Xin lỗi, tôi không thể tìm thấy thông tin về khối xét tuyển này."
            dispatcher.utter_message(llm_reply)
            return []
        
        # Truy vấn danh sách ngành theo khối từ database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT DISTINCT major_name FROM data WHERE subject_group LIKE ?",
            (f"%{subject_group}%",)
        )
        rows = cursor.fetchall()
        conn.close()
        
        if rows:
            major_list = [row[0] for row in rows]
            # Lấy tối đa 5 ngành nếu có nhiều hơn
            random_majors = random.sample(major_list, min(5, len(major_list)))
            formatted_response = "\n".join([f"{i+1}. {major}" for i, major in enumerate(random_majors)])
            response_text = f"Một số ngành xét tuyển theo khối {subject_group} là:\n{formatted_response}"
            # Gửi phản hồi và câu hỏi gợi ý tiếp theo
            dispatcher.utter_message(response_text)
            dispatcher.utter_message("Bạn còn muốn hỏi thêm thông tin gì nữa không?")
        else:
            dispatcher.utter_message(f"Xin lỗi, tôi không thể tìm thấy thông tin về ngành học theo khối {subject_group}.")
        
        return []

class ActionAskMajorNameListByPoint(Action):
    def name(self):
        return "action_ask_major_name_list_by_point"

    def extract_point_from_text(self, user_message: str):
        """
        Trích xuất số điểm (có thể là số nguyên hoặc thập phân)
        từ tin nhắn người dùng nếu entity 'user_point' bị thiếu.
        """
        match = re.search(r"\b\d+(\.\d+)?\b", user_message)
        return float(match.group()) if match else None

    def determine_query_type(self, user_message: str):
        """
        Phân tích chuỗi để xác định toán tử so sánh:
        - '>' nếu tin nhắn có từ khóa 'trên', 'cao hơn', 'lớn hơn'
        - '<' nếu tin nhắn có từ khóa 'dưới', 'thấp hơn', 'ít hơn'
        - '>=' nếu tin nhắn có từ 'trở lên', 'từ'
        - ngược lại mặc định '<='
        """
        user_message = user_message.lower()
        if any(kw in user_message for kw in ["trên", "cao hơn", "lớn hơn"]):
            return ">"
        if any(kw in user_message for kw in ["dưới", "thấp hơn", "ít hơn"]):
            return "<"
        if any(kw in user_message for kw in ["trở lên", "từ"]):
            return ">="
        return "<="  # Mặc định: nhỏ hơn hoặc bằng

    def run(self, dispatcher: CollectingDispatcher, tracker, domain):
        # Lấy tin nhắn và slot 'user_point' (nếu có)
        user_message = tracker.latest_message.get("text", "").strip()
        user_point = tracker.get_slot("user_point") or self.extract_point_from_text(user_message)

        # Kiểm tra người dùng có nhập điểm hay không
        if not user_point:
            dispatcher.utter_message("Bạn vui lòng cung cấp mức điểm để tôi có thể hỗ trợ.")
            return []

        # Chuyển user_point thành float, nếu không được => báo lỗi
        try:
            user_point = float(user_point)
        except ValueError:
            dispatcher.utter_message("Điểm bạn nhập không hợp lệ, vui lòng nhập số điểm chính xác.")
            return []

        # Xác định toán tử so sánh (>, <, >=, <=)
        operator = self.determine_query_type(user_message)

        # Tạo câu truy vấn: lấy cả tên ngành (major_name) và điểm (point)
        query = f"SELECT DISTINCT major_name, point FROM data WHERE point {operator} ? ORDER BY point ASC"

        # Thực hiện truy vấn
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(query, (user_point,))
            result = cursor.fetchall()

        # Tạo chuỗi hiển thị toán tử cho thân thiện (vd: 'lớn hơn', 'thấp hơn')
        operator_text = operator
        if operator_text == ">":
            operator_text = "lớn hơn"
        elif operator_text == "<":
            operator_text = "thấp hơn"
        elif operator_text == ">=":
            operator_text = "từ"
        elif operator_text == "<=":
            operator_text = "nhỏ hơn hoặc bằng"

        # Nếu có kết quả => trả về danh sách
        if result:
            # result là list các tuple (major_name, point)
            formatted_response = "\n".join(
                f"{i+1}. {row[0]} (Điểm chuẩn: {row[1]})"
                for i, row in enumerate(result)
            )
            dispatcher.utter_message(
                f"Các ngành có điểm chuẩn {operator_text} {user_point} gồm:\n{formatted_response}"
            )
            dispatcher.utter_message("Bạn còn muốn hỏi thêm thông tin gì nữa không?")
        else:
            # Không có ngành nào phù hợp
            dispatcher.utter_message(
                f"Xin lỗi, không có ngành nào có điểm chuẩn {operator_text} {user_point}."
            )

        return []
    
class ActionCallLLM(Action):
    def name(self):
        return "action_call_llm"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain):
        user_message = tracker.latest_message.get("text", "").strip()
        prompt = f"Vì bạn là chatbot tư vấn tuyển sinh Trường Đại học Công Nghệ Thông Tin và Truyền Thông Thái Nguyên năm 2025 trả lời câu: {user_message} cho phù hợp và hãy trình bày ngắn gọn, khoa học, dễ hiểu và đi nội dung chính và đặt một câu hỏi tiếp theo hợp lý về tư vấn tuyển sinh để gợi ý cho người dùng tiếp tục cuộc trò chuyện."

        m = _gemini()
        if not m:
            llm_reply = "Xin lỗi, tôi không thể trả lời câu hỏi này ngay bây giờ."
        else:
            try:
                response = m.generate_content(prompt)
                llm_reply = response.text if response else "Xin lỗi, tôi không thể trả lời câu hỏi này ngay bây giờ."
            except Exception as e:
                llm_reply = "Xin lỗi, hiện tại tôi không thể xử lý câu hỏi này."

        dispatcher.utter_message(llm_reply)
        return []

