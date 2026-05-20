import streamlit as st
import os
import sys
import urllib.parse
import base64
import json

# Trỏ đường dẫn ra thư mục gốc để import db
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db

# ==========================================
# 1. CẤU HÌNH TRANG & THƯ MỤC DATA
# ==========================================
st.set_page_config(page_title="My Library | Hệ thống Tài liệu", page_icon="📚", layout="wide", initial_sidebar_state="expanded")

# BIẾN BẢO VỆ CHỐNG LỖI MỞ 2 DIALOG CÙNG LÚC
show_preview = True 

USER_DATA_DIR = "user_data"
if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)

# ==========================================
# 2. PHỤC HỒI SESSION & KIỂM TRA ĐĂNG NHẬP
# ==========================================
if st.query_params.get("logged_in") == "true":
    st.session_state.logged_in = True
    st.session_state.username = st.query_params.get("username", "")
    st.session_state.user_id = st.query_params.get("user_id", None)
    if "university" in st.query_params:
        st.session_state.university = st.query_params.get("university", "")

if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Bạn cần đăng nhập để xem thư viện cá nhân!")
    st.page_link("main.py", label="Quay lại trang chủ đăng nhập")
    st.stop()

if 'recent_docs' not in st.session_state:
    st.session_state.recent_docs = []
    if st.session_state.user_id:
        try:
            with open(os.path.join(USER_DATA_DIR, f"recent_{st.session_state.user_id}.json"), "r", encoding="utf-8") as f:
                st.session_state.recent_docs = json.load(f)
        except:
            pass

# ==========================================
# 3. CSS TÙY CHỈNH
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    .stApp, p, div, h1, h2, h3, h4, h5, h6, a, button, input, label, span { font-family: 'Inter', sans-serif; }
    .material-symbols-outlined, span[class*="material-symbols"] {
        font-family: 'Material Symbols Outlined' !important;
        font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24 !important;
        vertical-align: middle;
    }

    [data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarHeader"] { display: none !important; }
    [data-testid="stHeader"], [data-testid="stToolbar"], .stAppDeployButton, [data-testid="stSkeleton"] { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }

    section[data-testid="stSidebar"] { 
        display: block !important; width: 280px !important; min-width: 280px !important; max-width: 280px !important; 
        transform: translateX(0px) !important; visibility: visible !important;
        background-color: #ffffff !important; border-right: 1px solid #e2e8f0 !important; 
        position: relative !important; margin-left: 0px !important;
    }
    section[data-testid="stSidebar"] > div {
        display: block !important; width: 280px !important; visibility: visible !important;
        opacity: 1 !important; transform: translateX(0px) !important;
    }

    .block-container { padding-top: 1.5rem !important; padding-bottom: 3rem !important; max-width: 1100px; }
    .horizontal-scroll { display: flex; overflow-x: auto; gap: 16px; padding-bottom: 20px; scrollbar-width: none; flex-wrap: wrap; }
    .horizontal-scroll::-webkit-scrollbar { display: none; }
    .doc-mini-card { min-width: 220px; width: 220px; display: flex; flex-direction: column; cursor: pointer; margin-bottom: 10px; }
    .doc-mini-thumb { background-color: #ffffff; height: 160px; border-radius: 12px; display: flex; justify-content: center; align-items: center; position: relative; border: 1px solid #e2e8f0; margin-bottom: 12px; transition: 0.2s; }
    .doc-mini-thumb:hover { border-color: #3b82f6; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    .page-badge { display: none !important; position: absolute; bottom: 8px; right: 8px; background: #f8fafc; padding: 2px 8px; border-radius: 8px; font-size: 12px; font-weight: 700; color: #64748b; border: 1px solid #e2e8f0; }
    .doc-mini-title { font-size: 14px; font-weight: 600; color: #3b82f6; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-bottom: 4px;}
    .doc-mini-title:hover { text-decoration: underline; }
    .doc-mini-meta { font-size: 12px; color: #94a3b8; margin-bottom: 8px; }
    .doc-mini-rating { font-size: 12px; font-weight: 700; color: #22c55e; display: flex; align-items: center;}

    [data-testid="stSidebar"] button[kind="secondary"] { background: transparent !important; border: none !important; box-shadow: none !important; color: #3b82f6 !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; justify-content: flex-start !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; justify-content: center !important; margin: 15px 0 !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { font-weight: 400 !important; font-size: 16px !important; }

    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background: transparent !important; border: none !important; }
    a[data-testid="stPageLink-NavLink"] p { color: #475569 !important; font-weight: 500 !important; font-size: 15px !important; }
    a[data-testid="stPageLink-NavLink"]:hover { background-color: #f1f5f9 !important; }
    a[aria-current="page"] { background-color: #f1f5f9 !important; }
    a[aria-current="page"] p { color: #0f172a !important; font-weight: 600 !important; }

    .lib-section-title { font-size: 22px; font-weight: 700; color: #0f172a; margin-top: 30px; margin-bottom: 15px; }
    .info-box { background-color: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; padding: 16px; color: #475569; font-size: 14px; display: flex; align-items: center; gap: 12px; margin-bottom: 10px;}
    .info-box .icon { color: #3b82f6; font-size: 20px; }
    
    div[data-testid="stExpander"], div[data-testid="stExpander"] details { border: none !important; background: transparent !important; box-shadow: none !important; }
    div[data-testid="stExpander"] details summary { padding: 8px 12px !important; border-radius: 8px !important; margin-bottom: 2px !important; border: none !important; outline: none !important; }
    div[data-testid="stExpander"] details summary:hover { background-color: #f1f5f9 !important; }
    div[data-testid="stExpander"] details summary p { font-size: 15px !important; font-weight: 500 !important; color: #475569 !important; margin-bottom: 0 !important; }
    div[data-testid="stExpander"] details summary svg { color: #475569 !important; }
    div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] { padding-left: 10px !important; padding-right: 10px !important; padding-top: 0 !important; font-size: 14px !important; color: #64748b !important; border: none !important; }
    
    [data-testid="stPopoverBody"] { border-radius: 16px !important; box-shadow: 0 10px 30px rgba(0,0,0,0.1) !important; width: 340px !important; border: 1px solid #e2e8f0 !important; padding: 16px 8px !important;}
    .menu-desc { font-size: 13px; color: #64748b; margin-top: -12px; margin-bottom: 16px; margin-left: 42px; line-height: 1.4; padding-right: 10px; }

    .recent-item { text-decoration: none; display: flex; align-items: flex-start; gap: 10px; margin-bottom: 6px; padding: 8px 12px; border-radius: 8px; transition: 0.2s; }
    .recent-item:hover { background-color: #f1f5f9; }
    .recent-item .material-symbols-outlined { color: #93c5fd; font-size: 18px; margin-top: 2px; }
    .recent-item .recent-title { color: #475569; font-size: 14px; font-weight: 500; line-height: 1.4; }
    .recent-item:hover .recent-title { color: #0f172a; }

    /* 🔥 CSS NÚT ADD COURSES Ở SIDEBAR 🔥 */
    .sidebar-add-course-btn + div[data-testid="stButton"] button {
        border: 1px solid #cbd5e1 !important;
        border-radius: 50px !important;
        padding: 5px 15px !important;
        justify-content: center !important;
        width: 100% !important;
        margin-top: 10px !important;
        margin-bottom: 5px !important;
        background-color: transparent !important;
    }
    .sidebar-add-course-btn + div[data-testid="stButton"] button p {
        color: #475569 !important;
        font-weight: 500 !important;
        font-size: 14px !important;
        margin: 0 !important;
    }
    .sidebar-add-course-btn + div[data-testid="stButton"] button:hover {
        background-color: #f1f5f9 !important;
        border-color: #94a3b8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 4. DIALOGS 
# ==========================================
@st.dialog("Choose University")
def edit_profile_dialog():
    try:
        universities = db.get_universities()
        uni_options = {u["UniversityName"]: u["UniversityID"] for u in universities}
    except:
        uni_options = {"ptit": 1, "ftu": 2, "hust": 3}
        
    selected_uni = st.selectbox(
        "Select your university",
        options=list(uni_options.keys()) if uni_options else ["No universities"]
    )
    
    if st.button("Save University", type="primary", use_container_width=True):
        if uni_options and selected_uni != "No universities":
            try: db.update_user_university(st.session_state.user_id, uni_options[selected_uni])
            except: pass
            st.session_state.university = selected_uni
            st.query_params["university"] = st.session_state.university 
        st.success("Cập nhật thành công!")
        st.rerun()

# 🔥 BẢN VÁ: THÊM KEY VÀ KIỂM TRA ĐIỂM TẠI ĐÂY
@st.dialog("Xem trước tài liệu", width="large")
def preview_document_dialog(doc):
    doc_id = str(doc.get('DocumentID', 'unknown'))
    
    st.subheader(doc.get('Title', 'Untitled'))
    st.caption(f"Danh mục: {doc.get('CategoryName', 'Chung')} | Lượt đánh giá: {doc.get('RatingCount', 0)}")
    
    file_path = doc.get('FilePath', '') 
    
    if file_path and os.path.exists(file_path):
        if file_path.lower().endswith('.pdf'):
            try:
                with open(file_path, "rb") as f:
                    base64_pdf = base64.b64encode(f.read()).decode('utf-8')
                st.markdown(f'''<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600px" style="border: 1px solid #cbd5e1; border-radius: 8px;"></iframe>''', unsafe_allow_html=True)
            except Exception as e: st.error(f"Lỗi khi đọc file: {e}")
        else: st.info("Định dạng file này chưa được hỗ trợ xem trước trên nền tảng. Vui lòng tải xuống để xem.")
    else:
        st.markdown("""<div style='width: 100%; height: 400px; background-color: #f8fafc; border-radius: 12px; display: flex; justify-content: center; align-items: center; border: 2px dashed #cbd5e1; margin-bottom: 20px;'><div style='text-align: center;'><span class="material-symbols-outlined" style="font-size: 48px; color: #94a3b8;">broken_image</span><p style='color: #64748b; font-weight: 500; font-size: 15px;'>Không tìm thấy nội dung file trên máy chủ</p></div></div>""", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    paid_key = f"paid_{doc_id}"
    if paid_key not in st.session_state: st.session_state[paid_key] = False

    with col1:
        if st.button("Đóng", use_container_width=True, key=f"close_btn_{doc_id}"):
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            st.rerun()
    with col2:
        if file_path and os.path.exists(file_path):
            if not st.session_state.logged_in:
                st.button("Đăng nhập để tải xuống", disabled=True, use_container_width=True, key=f"req_login_btn_{doc_id}")
            else:
                if st.session_state[paid_key]:
                    with open(file_path, "rb") as f:
                        st.download_button("⬇️ Tải xuống ngay", data=f, file_name=os.path.basename(file_path), type="primary", use_container_width=True, key=f"dl_now_btn_{doc_id}")
                else:
                    user_credits = db.get_user_credits(st.session_state.user_id)
                    if user_credits > 0:
                        if st.button(f"🔓 Mở khóa tải (-1 Credit) | Dư: {user_credits}", type="primary", use_container_width=True, key=f"unlock_btn_{doc_id}"):
                            if db.deduct_credit(st.session_state.user_id):
                                st.session_state[paid_key] = True
                                st.rerun()
                            else: st.error("Lỗi: Không thể trừ Credit!")
                    else:
                        st.button("⚠️ Yêu cầu: Upload 1 tài liệu để Tải", disabled=True, use_container_width=True, key=f"no_credit_btn_{doc_id}")
        else: 
            st.button("Tải xuống / Chi tiết", type="primary", use_container_width=True, disabled=True, key=f"disabled_dl_btn_{doc_id}")

@st.dialog("Thêm môn học vào thư viện")
def add_course_popup():
    st.write("Chọn trường và môn học bạn muốn theo dõi.")
    try:
        if hasattr(db, 'get_all_courses'): all_courses = db.get_all_courses()
        else:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True, buffered=True)
            cursor.execute("SELECT * FROM courses")
            all_courses = cursor.fetchall()
            cursor.close()
            conn.close()
        universities = db.get_universities()
        uni_list = [u["UniversityName"] for u in universities]
    except:
        all_courses = []
        uni_list = []
        
    if not uni_list:
        st.info("Chưa có dữ liệu trường học.")
        return
        
    user_uni = st.session_state.get("university", "")
    default_idx = uni_list.index(user_uni) if user_uni in uni_list else 0
    selected_uni = st.selectbox("1. Chọn trường Đại học", options=uni_list, index=default_idx)
    uni_courses = [c for c in all_courses if c.get('University') == selected_uni]
    
    if not uni_courses: st.warning(f"Chưa có môn học nào thuộc {selected_uni}.")
    else:
        course_opts = {f"{c.get('CourseCode', '')} - {c.get('CourseName', '')}": c for c in uni_courses}
        selected_course_label = st.selectbox("2. Chọn môn học", options=list(course_opts.keys()))
        
        if st.button("Xác nhận thêm", use_container_width=True, type="primary"):
            c_code = course_opts[selected_course_label].get('CourseCode', '')
            c_name = course_opts[selected_course_label].get('CourseName', '')
            c_id = course_opts[selected_course_label].get('CourseID')
            success = False
            
            try:
                conn = db.get_connection()
                cursor = conn.cursor(buffered=True)
                try:
                    cursor.execute("INSERT IGNORE INTO user_courses (UserID, CourseID) VALUES (%s, %s)", (st.session_state.user_id, c_id))
                    conn.commit()
                    success = True
                except:
                    try:
                        cursor.execute("INSERT IGNORE INTO usercourses (UserID, CourseID) VALUES (%s, %s)", (st.session_state.user_id, c_id))
                        conn.commit()
                        success = True
                    except: pass
                finally:
                    cursor.close()
                    conn.close()
            except: pass
            
            if not success:
                try: success = db.add_new_course_to_user(st.session_state.user_id, c_code, c_name)
                except Exception as e:
                    st.error(f"Lỗi truy vấn Database: {e}")
                    return

            if success:
                st.success(f"Đã thêm môn {c_name} thành công!")
                st.rerun() 
            else: st.error("Lỗi: Không thể lưu vào cơ sở dữ liệu.")

# ==========================================
# 5. SIDEBAR GIAO DIỆN CHUẨN
# ==========================================
safe_username = urllib.parse.quote(st.session_state.username) if st.session_state.username else ""
safe_uni = urllib.parse.quote(st.session_state.university) if st.session_state.university else ""
base_user_params = f"&logged_in=true&username={safe_username}&user_id={st.session_state.user_id}&university={safe_uni}"

with st.sidebar:
    display_name = st.session_state.username if st.session_state.username else "Guest user"
    uni_text = st.session_state.university if st.session_state.university else "+ Add your university or school"
    try: stats = db.get_user_stats(st.session_state.username) if st.session_state.username else {"uploads": 0, "upvotes": 0}
    except: stats = {"uploads": 0, "upvotes": 0}
    
    c1, c2 = st.columns([0.8, 4.2])
    with c1: st.markdown(f'<img src="https://ui-avatars.com/api/?name={display_name}&background=2f3f4f&color=fff&rounded=true&size=42" style="margin-top: 4px;">', unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div style='font-weight:700; font-size:16px; color:#0f172a; margin-bottom: 2px;'>{display_name}</div>", unsafe_allow_html=True)
        if st.button(uni_text, key="uni_btn_sidebar"):
            show_preview = False
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            edit_profile_dialog()
            
    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; text-align: center; margin: 10px 10px 20px 10px;">
        <div><div style="font-weight: 700; font-size: 18px; color: #0f172a;">0</div><div style="font-size: 13px; color: #64748b;">Followers</div></div>
        <div><div style="font-weight: 700; font-size: 18px; color: #0f172a;">{stats.get('uploads',0)}</div><div style="font-size: 13px; color: #64748b;">Uploads</div></div>
        <div><div style="font-weight: 700; font-size: 18px; color: #0f172a;">{stats.get('upvotes',0)}</div><div style="font-size: 13px; color: #64748b;">Upvotes</div></div>
    </div>
    """, unsafe_allow_html=True)
    
    
    with st.popover("New", use_container_width=True, icon=":material/add:"):
        def render_popover_item(filepath, label, icon, desc, color):
            icon_name = icon.replace(':material/','').replace(':','')
            filename = filepath.split('/')[-1].replace('.py', '')
            page_url = filename.split('_', 1)[-1] if '_' in filename else filename
            params = base_user_params.replace('&', '?', 1) if base_user_params else ""
            st.markdown(f'''<a href="{page_url}{params}" target="_self" style="text-decoration: none; display: block; color: inherit;"><div style="padding: 5px 14px; display: flex; align-items: center; gap: 12px; border-radius: 8px; cursor: pointer;"><span class="material-symbols-outlined" style="color:{color}; font-size: 24px;">{icon_name}</span><span style="color: #0f172a; font-weight: 600; font-size: 15px;">{label}</span></div></a>''', unsafe_allow_html=True)
            st.markdown(f"<div class='menu-desc'>{desc}</div><hr style='margin: 0 10px 10px 10px; border-color: #f1f5f8;'>", unsafe_allow_html=True)

        render_popover_item("pages/8_Upload.py", "Upload", ":material/cloud_upload:", "Contribute to the community and earn premium", "#74b5d3")
        render_popover_item("pages/3_Ask_AI.py", "AI question", ":material/forum:", "Ask a study question and get an answer in seconds", "#d8b4fe")
        
    st.write("<div style='height: 5px;'></div>", unsafe_allow_html=True)
    st.page_link("main.py", label="Home", icon=":material/home:")
    if os.path.exists("pages/1_My_Library.py"): st.page_link("pages/1_My_Library.py", label="My Library", icon=":material/local_library:")
    if os.path.exists("pages/3_Ask_AI.py"): st.page_link("pages/3_Ask_AI.py", label="Ask AI", icon=":material/forum:")
    
    with st.expander("Recent", icon=":material/schedule:"):
        if not st.session_state.recent_docs:
            st.markdown("<div style='color: #64748b; font-size: 14px; padding-left: 12px;'>No recent items yet</div>", unsafe_allow_html=True)
        else:
            for r_doc in st.session_state.recent_docs:
                r_id = str(r_doc.get('DocumentID', ''))
                st.markdown(f'''<a href="?preview_id={r_id}{base_user_params}" target="_self" class="recent-item"><span class="material-symbols-outlined">description</span><span class="recent-title">{r_doc.get('Title', 'Untitled')}</span></a>''', unsafe_allow_html=True)
    
    st.markdown("<div style='font-size: 13px; color: #64748b; margin: 15px 0 8px 14px; font-weight: 500;'>My Library</div>", unsafe_allow_html=True)
    
    with st.expander("Courses", icon=":material/folder:"):
        try: courses = db.get_user_courses(st.session_state.user_id)
        except: courses = []
        if not courses: st.write("No courses yet")
        else:
            for c in courses:
                if st.button(f"📘 {c['CourseCode']} - {c['CourseName']}", key=f"course_{c['CourseID']}"):
                    if "preview_id" in st.query_params: del st.query_params["preview_id"]
                    st.session_state.selected_course = c['CourseID']
                    st.rerun()

        # 🔥 Thêm Nút "Add Courses" ở thanh Sidebar
        st.markdown('<div class="sidebar-add-course-btn"></div>', unsafe_allow_html=True)
        if st.button("+ Add Courses", use_container_width=True, key="add_course_sidebar_btn"):
            add_course_popup()

    st.write("<br>", unsafe_allow_html=True)
    if st.session_state.logged_in:
        if st.button("🚪 Log out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.recent_docs = [] 
            st.query_params.clear() 
            st.rerun()

# ==========================================
# 6. NỘI DUNG CHÍNH (MY LIBRARY)
# ==========================================
st.markdown("<h1 style='font-size: 32px; font-weight: 800; color: #0f172a;'>My Library</h1>", unsafe_allow_html=True)

# --- MỤC 1: TÀI LIỆU CỦA TÔI (MY UPLOADS) VÀ LỌC THEO MÔN HỌC ---
try: 
    my_docs = db.get_user_documents(st.session_state.user_id) 
except: 
    my_docs = []

# -------------------------------------------------------------
# 🔥 BẢN VÁ TỐI THƯỢNG: ÉP LẤY LẠI COURSE_ID TRỰC TIẾP TỪ CƠ SỞ DỮ LIỆU
# -------------------------------------------------------------
try:
    conn = db.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM documents WHERE UserID = %s", (st.session_state.user_id,))
    db_docs = cursor.fetchall()
    cursor.close()
    conn.close()
    
    # Nếu my_docs rỗng (do hàm cũ bị lỗi/không lấy đúng user), lấy luôn từ truy vấn trực tiếp
    if not my_docs and db_docs:
        my_docs = db_docs
        
    # Tạo danh bạ ánh xạ ID Tài liệu -> ID Môn học
    course_map = {}
    for row in db_docs:
        d_id = str(row.get('DocumentID', row.get('ID', row.get('document_id', ''))))
        c_id = row.get('CourseID', row.get('course_id'))
        if c_id is not None and str(c_id).strip() != "" and str(c_id).strip() != "None":
            course_map[d_id] = str(c_id)
            
    # Gắn trả lại CourseID cho các tài liệu hiển thị
    for d in my_docs:
        d_id = str(d.get('DocumentID', d.get('ID', '')))
        if d_id in course_map:
            d['CourseID'] = course_map[d_id]
            d['course_id'] = course_map[d_id]
except Exception as e:
    pass
# -------------------------------------------------------------

selected_course_id = st.session_state.get("selected_course")
course_title_append = ""

# XỬ LÝ LỌC TÀI LIỆU
if selected_course_id:
    try:
        courses = db.get_user_courses(st.session_state.user_id)
        c_info = next((c for c in courses if str(c['CourseID']) == str(selected_course_id)), None)
        if c_info:
            course_title_append = f" <span style='font-size: 18px; color: #3b82f6;'>({c_info['CourseName']})</span>"
    except: pass
    
    # Áp dụng bộ lọc chính thức
    my_docs = [d for d in my_docs if str(d.get('CourseID', d.get('course_id', ''))) == str(selected_course_id)]

st.markdown(f"<div class='lib-section-title'>My Uploaded Documents{course_title_append}</div>", unsafe_allow_html=True)

if selected_course_id:
    def clear_filter():
        del st.session_state["selected_course"]
    st.button("❌ Bỏ lọc (Xem tất cả tài liệu)", on_click=clear_filter)

if not my_docs:
    if selected_course_id:
        st.markdown("""
        <div class="info-box">
            <span class="material-symbols-outlined icon">info</span>
            Bạn chưa tải lên tài liệu nào thuộc môn học này. Hãy bấm phần Upload bên Sidebar để thêm mới nhé!
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="info-box">
            <span class="material-symbols-outlined icon">info</span>
            You haven't uploaded any documents yet. Use the + New button to contribute to the community.
        </div>
        """, unsafe_allow_html=True)
else:
    html_cards = "<div class='horizontal-scroll'>"
    for idx, d in enumerate(my_docs):
        title = d.get('Title', 'Tài liệu không tên')
        category = d.get('CategoryName', 'Chung')
        mock_pages = len(title) % 30 + 5 
        mock_likes = int((float(d.get('AvgRating', 0)) / 5) * 100) if d.get('AvgRating') else 100
        mock_votes = d.get('RatingCount', 0)
        doc_id = str(d.get('DocumentID', idx)) 
        
        card = f"""
        <a href="?preview_id={doc_id}{base_user_params}" target="_self" style="text-decoration: none; color: inherit; display: block;">
            <div class="doc-mini-card">
                <div class="doc-mini-thumb">
                    <span class="material-symbols-outlined" style="font-size: 70px; color: #cbd5e1;">description</span>
                </div>
                <div class="doc-mini-title" title="{title}">{title}</div>
                <div class="doc-mini-meta">{category}</div>
                <div class="doc-mini-rating">
                    <span class="material-symbols-outlined" style="font-size: 16px; margin-right: 4px;">thumb_up</span> {mock_likes}% <span style="color: #94a3b8; font-weight: 500; margin-left: 4px;">({mock_votes})</span>
                </div>
            </div>
        </a>
        """
        html_cards += card.replace('\n', '') 
    html_cards += "</div>"
    st.markdown(html_cards, unsafe_allow_html=True)

# --- MỤC 2: MY COURSES ---
st.markdown("<div class='lib-section-title'>My courses</div>", unsafe_allow_html=True)

with st.container():
    col1, col2 = st.columns([5,1], vertical_alignment="center")
    with col1:
        st.markdown("""
        <div style="background:#f0fdf4; border:1px solid #dcfce7; border-radius:16px; padding:20px;">
            <h4 style="margin:0; color:#166534;">
                Find courses to follow and start your own library.
            </h4>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        if st.button("Thêm khóa học", icon=":material/add:"): add_course_popup()

st.markdown("</div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown("<div class='lib-section-title'>My Projects</div>", unsafe_allow_html=True)
    st.markdown("""<div class="info-box"><span class="material-symbols-outlined icon">info</span>You are not following any courses or books yet. Use the search bar to find your courses and books and follow them.</div>""", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='lib-section-title'>My quizzes</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box"><span class="material-symbols-outlined icon">info</span>Once you create your first quiz, it will appear here.</div>
    <button style="background: white; border: 1px solid #cbd5e1; border-radius: 50px; padding: 8px 16px; font-weight: 600; color: #0f172a; display: inline-flex; align-items: center; gap: 8px; font-size: 14px; cursor: pointer; margin-top: 10px;">
        <span class="material-symbols-outlined" style="font-size: 18px;">add</span> Create Quiz
    </button>
    """, unsafe_allow_html=True)

# ==========================================
# 7. LOGIC XỬ LÝ PREVIEW DIALOG
# ==========================================
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    all_available_docs = my_docs + st.session_state.recent_docs
    selected_doc = next((d for d in all_available_docs if str(d.get('DocumentID', '')) == p_id), None)
    
    if selected_doc:
        doc_to_save = {
            'DocumentID': str(selected_doc.get('DocumentID', '')),
            'Title': selected_doc.get('Title', 'Untitled'),
            'CategoryName': selected_doc.get('CategoryName', 'Chung'),
            'RatingCount': selected_doc.get('RatingCount', 0),
            'FilePath': selected_doc.get('FilePath', '')
        }
        st.session_state.recent_docs = [d for d in st.session_state.recent_docs if str(d.get('DocumentID', '')) != doc_to_save['DocumentID']]
        st.session_state.recent_docs.insert(0, doc_to_save)
        st.session_state.recent_docs = st.session_state.recent_docs[:3]
        if st.session_state.user_id:
            try:
                with open(os.path.join(USER_DATA_DIR, f"recent_{st.session_state.user_id}.json"), "w", encoding="utf-8") as f:
                    json.dump(st.session_state.recent_docs, f, ensure_ascii=False)
            except: pass
        preview_document_dialog(selected_doc)