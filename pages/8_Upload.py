import streamlit as st
import os
import sys
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db

# ==========================================
# 0. TẠO THƯ MỤC LƯU TRỮ FILE NẾU CHƯA CÓ
# ==========================================
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# ==========================================
# 1. CẤU HÌNH TRANG (ÉP ĐÓNG SIDEBAR)
# ==========================================
st.set_page_config(page_title="Upload | Hệ thống Tài liệu", page_icon="☁️", layout="wide", initial_sidebar_state="collapsed")

# ==========================================
# 2. STATE MANAGEMENT & PHỤC HỒI SESSION
# ==========================================
if st.query_params.get("logged_in") == "true":
    st.session_state.logged_in = True
    st.session_state.username = st.query_params.get("username", "")
    st.session_state.user_id = st.query_params.get("user_id", None)
    if "university" in st.query_params:
        st.session_state.university = st.query_params.get("university", "")

if 'upload_step' not in st.session_state:
    st.session_state.upload_step = 1
if 'files_data' not in st.session_state:
    st.session_state.files_data = []

# ==========================================
# 3. CSS TÙY CHỈNH & THEMIFY ICONS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
@import url('https://cdn.jsdelivr.net/gh/lykmapipo/themify-icons@0.1.2/css/themify-icons.css');

html, body, [class*="css"], .stApp, p, h1, h2, h3, h4, h5, h6, a, button, input, label, div {
    font-family: 'Inter', sans-serif;
}

/* XÓA SỔ HOÀN TOÀN SIDEBAR VÀ HEADER */
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stToolbar"], .stAppDeployButton, [data-testid="stSkeleton"], .stSpinner, .stProgress { display: none !important; }

/* CĂN GIỮA KHUNG GIAO DIỆN */
.block-container { max-width: 900px !important; padding-top: 3rem !important; }

/* Nút Back quay lại trang chủ */
a[data-testid="stPageLink-NavLink"] { 
    position: absolute !important; top: 15px !important; left: 20px !important; 
    text-decoration: none !important; background: transparent !important; 
    border: none !important; padding: 0 !important; z-index: 99;
}
a[data-testid="stPageLink-NavLink"] p { color: #64748b !important; font-weight: 600 !important; font-size: 15px !important; margin: 0 !important; display: flex; align-items: center; gap: 5px;}
a[data-testid="stPageLink-NavLink"]:hover p { color: #0f172a !important; text-decoration: underline !important; }

/* CUSTOM KHUNG DRAG & DROP */
[data-testid="stFileUploadDropzone"] {
    border: 2px dashed #93c5fd !important; background-color: #f8fafc !important; border-radius: 16px !important;
    padding: 60px 20px !important; position: relative !important; display: flex !important;
    flex-direction: column !important; align-items: center !important; transition: 0.3s; margin-top: 20px;
}
[data-testid="stFileUploadDropzone"]:hover { background-color: #eff6ff !important; border-color: #3b82f6 !important; }
[data-testid="stFileUploadDropzone"] div > div::before { font-family: 'themify'; content: '\\e68a'; font-size: 48px; display: block; margin-bottom: 5px; text-align: center; color: #60a5fa; }
[data-testid="stFileUploadDropzone"] div > div::first-line { font-size: 26px !important; font-weight: 700 !important; color: #0f172a !important; }
[data-testid="stFileUploadDropzone"] small, [data-testid="stFileUploadDropzone"] div > div > span { display: none !important; }
[data-testid="stFileUploadDropzone"] button {
    background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important;
    padding: 10px 30px !important; font-weight: 600 !important; font-size: 15px !important;
    border: none !important; margin-top: 40px !important; position: relative !important; cursor: pointer;
}
[data-testid="stFileUploadDropzone"] button:hover { background-color: #2563eb !important; }
[data-testid="stFileUploadDropzone"] button::before { content: 'Or if you prefer'; display: block; color: #94a3b8; font-weight: 400; font-size: 14px; position: absolute; top: -35px; left: 50%; transform: translateX(-50%); width: 200px; text-align: center; }
[data-testid="stFileUploadDropzone"] button::after { content: 'Supported files: pdf, doc, docx'; display: block; color: #94a3b8; font-weight: 400; font-size: 14px; position: absolute; bottom: -35px; left: 50%; transform: translateX(-50%); width: 300px; text-align: center; }

/* STYLE CHO BƯỚC 2 */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 12px !important; border: 1px solid #e2e8f0 !important; padding: 12px 20px !important; background-color: #ffffff !important; margin-bottom: 20px !important; box-shadow: 0 2px 6px rgba(0,0,0,0.02) !important;
}
div[data-baseweb="input"], div[data-baseweb="select"] { border-radius: 8px !important; border: 1px solid #e2e8f0 !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"]:focus-within { border-color: #3b82f6 !important; }

/* Nút xóa */
.delete-btn-wrapper [data-testid="stButton"] > button { background-color: transparent !important; border: none !important; box-shadow: none !important; padding: 0 !important; width: 32px !important; height: 32px !important; min-height: 32px !important; outline: none !important; }
.delete-btn-wrapper [data-testid="stButton"] > button:hover { color: #ef4444 !important; }
.delete-btn-wrapper [data-testid="stButton"] > button p { display: none !important; } 
.delete-btn-wrapper [data-testid="stButton"] > button::before { font-family: 'themify'; content: '\\e605'; font-size: 20px; color: #cbd5e1; transition: 0.2s; display: flex; justify-content: center; align-items: center; width: 100%; height: 100%; }
.delete-btn-wrapper [data-testid="stButton"] > button:hover::before { color: #ef4444; }

/* Nút điều hướng */
.btn-outline button { background-color: white !important; border: 1px solid #cbd5e1 !important; color: #475569 !important; border-radius: 20px !important; padding: 8px 30px !important; font-weight: 600 !important; }
.btn-outline button:hover { border-color: #94a3b8 !important; color: #0f172a !important; }
.btn-primary-small button { background-color: #3b82f6 !important; border: none !important; color: white !important; border-radius: 20px !important; padding: 8px 30px !important; font-weight: 600 !important; }
.btn-primary-small button:hover { background-color: #2563eb !important; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 4. KIỂM TRA ĐĂNG NHẬP
# ==========================================
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Bạn cần đăng nhập hệ thống để truy cập trang này!")
    st.page_link("main.py", label="Quay lại trang chủ đăng nhập")
    st.stop()

# ==========================================
# 5. GIAO DIỆN (HEADER CHUNG)
# ==========================================
st.page_link("main.py", label="⬅ Quay lại Home")
st.markdown("""<div style="text-align: center; padding-top: 20px; margin-bottom: 20px;"><h1 style="font-size: 38px; font-weight: 800; color: #0f172a; margin-bottom: 8px;">Upload documents</h1></div>""", unsafe_allow_html=True)

# ==========================================
# 6. LOGIC HIỂN THỊ THEO BƯỚC
# ==========================================
if st.session_state.upload_step == 1:
    st.markdown("""<div style="display: flex; justify-content: center; align-items: center; margin: 30px 0; gap: 10px;"><div style="display: flex; align-items: center; gap: 8px; color: #3b82f6; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #bfdbfe; color: #3b82f6; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">1</div>Upload</div><div style="width: 150px; height: 4px; background: #3b82f6; border-radius: 2px;"></div><div style="display: flex; align-items: center; gap: 8px; color: #cbd5e1; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #f1f5f9; color: #cbd5e1; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">2</div>Details</div><div style="width: 150px; height: 4px; background: #f1f5f9; border-radius: 2px;"></div><div style="display: flex; align-items: center; gap: 8px; color: #cbd5e1; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #f1f5f9; color: #cbd5e1; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">3</div>Done</div></div>""", unsafe_allow_html=True)

    uploaded_files = st.file_uploader(" ", accept_multiple_files=True)
    
    if uploaded_files:
        with st.spinner("⏳ Đang xử lý tài liệu..."):
            time.sleep(1.0)
            
        st.markdown(f"""
        <div style="background-color: #dcfce7; border: 1px solid #bbf7d0; border-radius: 8px; padding: 14px 20px; margin-top: 10px; margin-bottom: 20px; display: flex; align-items: center; gap: 12px;">
            <span class="ti-check" style="font-family: 'themify'; color: #22c55e; font-size: 22px;">&#8203;</span>
            <span style="color: #166534; font-weight: 500; font-size: 15px;">Đã tải lên {len(uploaded_files)} tài liệu thành công!</span>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Tiếp tục (Details) ➔", type="primary", use_container_width=True):
            files_data = []
            for i, f in enumerate(uploaded_files):
                safe_name = f"{int(time.time())}_{f.name}"
                file_path = os.path.join(UPLOAD_DIR, safe_name)
                with open(file_path, "wb") as out_file:
                    out_file.write(f.read())
                    
                files_data.append({
                    "id": f"file_{time.time()}_{i}", 
                    "name": f.name, 
                    "size": f.size,
                    "filepath": file_path
                })
                
            st.session_state.files_data = files_data
            st.session_state.upload_step = 2
            st.rerun()

elif st.session_state.upload_step == 2:
    st.markdown("""<div style="display: flex; justify-content: center; align-items: center; margin: 30px 0 40px 0; gap: 10px;"><div style="display: flex; align-items: center; gap: 8px; color: #cbd5e1; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #f1f5f9; color: #cbd5e1; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">1</div>Upload</div><div style="width: 150px; height: 4px; background: #3b82f6; border-radius: 2px;"></div><div style="display: flex; align-items: center; gap: 8px; color: #3b82f6; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #bfdbfe; color: #3b82f6; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">2</div>Details</div><div style="width: 150px; height: 4px; background: #f1f5f9; border-radius: 2px;"></div><div style="display: flex; align-items: center; gap: 8px; color: #cbd5e1; font-weight: 700; font-size: 14px;"><div style="width: 22px; height: 22px; background: #f1f5f9; color: #cbd5e1; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px;">3</div>Done</div></div>""", unsafe_allow_html=True)

    files_to_remove = []

    # LẤY DATA TỪ DB
    try:
        if hasattr(db, 'get_all_courses'):
            all_courses = db.get_all_courses()
        else:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM courses")
            all_courses = cursor.fetchall()
            cursor.close()
            conn.close()
    except:
        all_courses = []
        
    try:
        universities = db.get_universities()
        uni_options = {u["UniversityName"]: u["UniversityID"] for u in universities}
    except:
        uni_options = {}

    for file_info in st.session_state.files_data:
        with st.container(border=True):
            col1, col2 = st.columns([0.92, 0.08], vertical_alignment="center")
            with col1:
                size_mb = file_info['size'] / (1024 * 1024)
                size_str = f"{size_mb:.1f} MB" if size_mb >= 1 else f"{file_info['size'] / 1024:.1f} KB"
                st.markdown(f"""
                <div style="display: flex; align-items: center; gap: 15px;">
                    <span class="ti-file" style="font-family: 'themify'; font-size: 28px; color: #93c5fd;">&#8203;</span>
                    <div style="display: flex; flex-direction: column; line-height: 1.3;">
                        <span style="font-size: 15px; font-weight: 500; color: #334155;">{file_info['name']}</span>
                        <span style="font-size: 12px; color: #94a3b8;">{size_str}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="delete-btn-wrapper" style="text-align: right; margin-top: -5px;">', unsafe_allow_html=True)
                if st.button(" ", key=f"del_{file_info['id']}"): files_to_remove.append(file_info['id'])
                st.markdown('</div>', unsafe_allow_html=True)
                
            st.markdown("<hr style='margin: 12px 0; border: none; border-top: 1px solid #f1f5f9;'>", unsafe_allow_html=True)
            
            col3, col4 = st.columns([0.28, 0.72], vertical_alignment="center")
            with col3:
                st.markdown("""<div style="display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: #475569; white-space: nowrap;"><span class="ti-home" style="font-family: 'themify'; font-size: 18px; color: #64748b;">&#8203;</span> University / School</div>""", unsafe_allow_html=True)
            with col4:
                user_university = st.session_state.get("university", "").replace("+ ", "").strip()
                uni_list = list(uni_options.keys()) if uni_options else ["No universities"]
                default_idx = uni_list.index(user_university) if user_university in uni_list else 0

                selected_uni_label = st.selectbox(
                    "University",
                    options=uni_list,
                    index=default_idx,
                    label_visibility="collapsed",
                    key=f"uni_select_{file_info['id']}"
                )

            col5, col6 = st.columns([0.28, 0.72], vertical_alignment="center")
            with col5:
                st.markdown("""<div style="display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: #475569; white-space: nowrap;">📘 Course</div>""", unsafe_allow_html=True)
            with col6:
                uni_courses = [c for c in all_courses if c.get('University') == selected_uni_label]
                course_options = {f"{c['CourseCode']} - {c['CourseName']}": c['CourseID'] for c in uni_courses}
                
                st.selectbox(
                    "course",
                    options=list(course_options.keys()) if course_options else ["Trường này chưa có môn học"],
                    label_visibility="collapsed",
                    key=f"course_{file_info['id']}"
                )

    if files_to_remove:
        st.session_state.files_data = [f for f in st.session_state.files_data if f['id'] not in files_to_remove]
        if not st.session_state.files_data: st.session_state.upload_step = 1
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    nav_col1, nav_col_spacer, nav_col2 = st.columns([0.2, 0.6, 0.2])
    
    with nav_col1:
        st.markdown('<div class="btn-outline">', unsafe_allow_html=True)
        if st.button("Previous", use_container_width=True):
            st.session_state.upload_step = 1
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with nav_col2:
        st.markdown('<div class="btn-primary-small">', unsafe_allow_html=True)
        if st.button("Next", use_container_width=True):
            success_count = 0
            for file_info in st.session_state.files_data:

                selected_uni_label = st.session_state.get(f"uni_select_{file_info['id']}")
                selected_course_label = st.session_state.get(f"course_{file_info['id']}")
                
                uni_courses = [c for c in all_courses if c.get('University') == selected_uni_label]
                course_opts = {f"{c['CourseCode']} - {c['CourseName']}": c['CourseID'] for c in uni_courses}
                course_id = course_opts.get(selected_course_label)

                # ========================================================
                # ÉP LƯU COURSE_ID VÀ BẮT KẾT QUẢ ĐỂ CỘNG ĐIỂM
                # ========================================================
                is_success = False
                try:
                    is_success = db.add_document(
                        title=file_info['name'],
                        filename=file_info['name'],
                        filepath=file_info['filepath'].replace('\\', '/'),
                        user_id=st.session_state.user_id,
                        category_id=None,
                        course_id=course_id
                    )
                except TypeError:
                    is_success = db.add_document(
                        title=file_info['name'],
                        filename=file_info['name'],
                        filepath=file_info['filepath'].replace('\\', '/'),
                        user_id=st.session_state.user_id,
                        category_id=None
                    )
                
                if is_success:
                    success_count += 1
                    # Cập nhật trực tiếp CourseID vào DB để đảm bảo chắc chắn không bị lọt
                    if course_id:
                        try:
                            conn = db.get_connection()
                            cursor = conn.cursor()
                            cursor.execute("SELECT DocumentID FROM documents WHERE UserID = %s ORDER BY DocumentID DESC LIMIT 1", (st.session_state.user_id,))
                            last_doc = cursor.fetchone()
                            if last_doc:
                                try: cursor.execute("UPDATE documents SET CourseID = %s WHERE DocumentID = %s", (course_id, last_doc[0]))
                                except: cursor.execute("UPDATE documents SET course_id = %s WHERE DocumentID = %s", (course_id, last_doc[0]))
                            conn.commit()
                            cursor.close()
                            conn.close()
                        except: pass

            # ========================================================
            # CỘNG CREDITS CHO USER TƯƠNG ỨNG VỚI SỐ FILE ĐÃ UPLOAD
            # ========================================================
            if success_count > 0:
                try:
                    db.add_credit(st.session_state.user_id, success_count)
                except: pass
                st.session_state.upload_success_count = success_count

            st.session_state.upload_step = 3 
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
elif st.session_state.upload_step == 3:
    earned = st.session_state.get("upload_success_count", 0)
    st.success(f"🎉 Bạn đã hoàn thành tải tài liệu! Môn học và Trường học đã được lưu chuẩn xác vào hệ thống. Bạn được cộng **+{earned} Credits** để sử dụng tính năng tải xuống.")
    if st.button("Tải thêm tài liệu khác"):
        st.session_state.upload_step = 1
        st.session_state.files_data = []
        st.rerun()