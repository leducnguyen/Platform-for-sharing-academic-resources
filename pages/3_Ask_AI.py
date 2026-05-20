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
st.set_page_config(page_title="Ask AI | Hệ thống Tài liệu", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

# BIẾN BẢO VỆ CHỐNG LỖI MỞ 2 DIALOG CÙNG LÚC
show_preview = True 

USER_DATA_DIR = "user_data"
if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)

# ==========================================
# 2. PHỤC HỒI SESSION & KIỂM TRA ĐĂNG NHẬP
# ==========================================
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'username' not in st.session_state: st.session_state.username = ""
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'university' not in st.session_state: st.session_state.university = ""
if 'chat_history' not in st.session_state: st.session_state.chat_history = []

if st.query_params.get("logged_in") == "true":
    st.session_state.logged_in = True
    st.session_state.username = st.query_params.get("username", "")
    st.session_state.user_id = st.query_params.get("user_id", None)
    if "university" in st.query_params:
        st.session_state.university = st.query_params.get("university", "")

if 'recent_docs' not in st.session_state:
    st.session_state.recent_docs = []
    if st.session_state.user_id:
        try:
            with open(os.path.join(USER_DATA_DIR, f"recent_{st.session_state.user_id}.json"), "r", encoding="utf-8") as f:
                st.session_state.recent_docs = json.load(f)
        except:
            pass

# ==========================================
# 3. CSS CHUẨN UI/UX & ASK AI CUSTOM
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
    
    [data-testid="stSidebar"] button[kind="secondary"] { background: transparent !important; border: none !important; box-shadow: none !important; color: #3b82f6 !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; justify-content: flex-start !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; justify-content: center !important; margin: 15px 0 !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { font-weight: 400 !important; font-size: 16px !important; }

    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background: transparent !important; border: none !important; }
    a[data-testid="stPageLink-NavLink"] p { color: #475569 !important; font-weight: 500 !important; font-size: 15px !important; }
    a[data-testid="stPageLink-NavLink"]:hover { background-color: #f1f5f9 !important; }
    a[aria-current="page"] { background-color: #f1f5f9 !important; }
    a[aria-current="page"] p { color: #0f172a !important; font-weight: 600 !important; }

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

    /* ==========================================
       GIAO DIỆN ASK AI CỦA BẠN (Đã bọc để không lỗi Sidebar)
       ========================================== */
    .main-title{
        text-align:center;
        font-size:42px;
        font-weight:800;
        margin-top:20px;
        margin-bottom:30px;
        color:#0f172a;
    }

    /* USER */
    .user-wrap{
        display:flex;
        justify-content:flex-end;
        margin:12px 0;
    }

    .user-msg{
        background:#2563eb;
        color:white;
        padding:14px 18px;
        border-radius:18px 18px 4px 18px;
        max-width:70%;
        font-size:15px;
        line-height:1.7;
    }

    /* BOT */
    .bot-wrap{
        display:flex;
        justify-content:flex-start;
        margin:12px 0;
    }

    .bot-msg{
        background:white;
        border:1px solid #e2e8f0;
        padding:14px 18px;
        border-radius:18px 18px 18px 4px;
        max-width:70%;
        font-size:15px;
        line-height:1.7;
        box-shadow:0 2px 8px rgba(0,0,0,0.05);
    }

    /* BUTTON CHAT */
    [data-testid="stMainBlockContainer"] .stButton > button {
        width:100%;
        border-radius:14px !important;
        border:1px solid #dbeafe !important;
        background:#f8fafc !important;
        color:#0f172a !important;
        padding:14px !important;
        font-size:14px !important;
        font-weight:600 !important;
        margin-bottom:10px !important;
    }

    [data-testid="stMainBlockContainer"] .stButton > button:hover {
        background:#eff6ff !important;
        border-color:#60a5fa !important;
    }

    /* RESET */
    .reset-btn button{
        background:#ef4444 !important;
        color:white !important;
        border:none !important;
    }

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
@st.dialog("Tài khoản hệ thống")
def login_dialog():
    tab1, tab2 = st.tabs(["Đăng nhập", "Đăng ký"])
    with tab1:
        u = st.text_input("Tên đăng nhập:", key="login_u")
        p = st.text_input("Mật khẩu:", type="password", key="login_p")
        if st.button("Đăng nhập", type="primary", use_container_width=True):
            user = db.login_user(u, p)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = user['Username']
                st.session_state.user_id = user['UserID']
                st.rerun()
            else: st.error("Sai tài khoản hoặc mật khẩu!")
    with tab2:
        reg_u = st.text_input("Tên đăng nhập:", key="reg_u")
        reg_e = st.text_input("Email:", key="reg_e")
        reg_p = st.text_input("Mật khẩu:", type="password", key="reg_p")
        reg_p2 = st.text_input("Nhập lại mật khẩu:", type="password", key="reg_p2")
        if st.button("Đăng ký", type="primary", use_container_width=True):
            if not reg_u or not reg_e or not reg_p: st.error("Vui lòng điền đầy đủ thông tin!")
            elif reg_p != reg_p2: st.error("Mật khẩu nhập lại không khớp!")
            else:
                success = db.register_user(reg_u, reg_e, reg_p)
                if success: st.success("Đăng ký thành công! Vui lòng chuyển sang tab Đăng nhập.")
                else: st.error("Đăng ký thất bại! Tên đăng nhập hoặc email có thể đã tồn tại.")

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
            try:
                db.update_user_university(st.session_state.user_id, uni_options[selected_uni])
            except:
                pass
            st.session_state.university = selected_uni
            st.query_params["university"] = st.session_state.university 
        st.success("Cập nhật thành công!")
        st.rerun()

@st.dialog("Xem trước tài liệu", width="large")
def preview_document_dialog(doc):
    st.subheader(doc.get('Title', 'Untitled'))
    st.caption(f"Danh mục: {doc.get('CategoryName', 'Chung')} | Lượt đánh giá: {doc.get('RatingCount', 0)}")
    
    file_path = doc.get('FilePath', '') 
    
    if file_path and os.path.exists(file_path):
        if file_path.lower().endswith('.pdf'):
            try:
                with open(file_path, "rb") as f:
                    base64_pdf = base64.b64encode(f.read()).decode('utf-8')
                pdf_display = f'''
                    <iframe src="data:application/pdf;base64,{base64_pdf}" 
                            width="100%" height="600px" type="application/pdf"
                            style="border: 1px solid #cbd5e1; border-radius: 8px;">
                    </iframe>
                '''
                st.markdown(pdf_display, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Lỗi khi đọc file: {e}")
        else:
            st.info("Định dạng file này chưa được hỗ trợ xem trước trên nền tảng. Vui lòng tải xuống để xem.")
    else:
        st.markdown("""
            <div style='width: 100%; height: 400px; background-color: #f8fafc; border-radius: 12px; display: flex; justify-content: center; align-items: center; border: 2px dashed #cbd5e1; margin-bottom: 20px;'>
                <div style='text-align: center;'>
                    <span class="material-symbols-outlined" style="font-size: 48px; color: #94a3b8;">broken_image</span>
                    <p style='color: #64748b; font-weight: 500; font-size: 15px;'>Không tìm thấy nội dung file trên máy chủ</p>
                    <p style='color: #94a3b8; font-size: 13px;'>Vui lòng kiểm tra lại đường dẫn lưu trữ.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.write("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Đóng", use_container_width=True):
            if "preview_id" in st.query_params:
                del st.query_params["preview_id"]
            st.rerun()
    with col2:
        if file_path and os.path.exists(file_path):
            with open(file_path, "rb") as f:
                st.download_button(
                    label="Tải xuống / Chi tiết",
                    data=f,
                    file_name=os.path.basename(file_path),
                    type="primary",
                    use_container_width=True,
                    icon=":material/download:"
                )
        else:
            st.button("Tải xuống / Chi tiết", type="primary", use_container_width=True, icon=":material/download:", disabled=True)

@st.dialog("Thêm môn học vào thư viện")
def add_course_popup():
    st.write("Chọn trường và môn học bạn muốn theo dõi.")
    
    try:
        if hasattr(db, 'get_all_courses'):
            all_courses = db.get_all_courses()
        else:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True, buffered=True)
            cursor.execute("SELECT * FROM courses")
            all_courses = cursor.fetchall()
            cursor.close()
            conn.close()
            
        universities = db.get_universities()
        uni_list = [u["UniversityName"] for u in universities]
    except Exception as e:
        all_courses = []
        uni_list = []
        
    if not uni_list:
        st.info("Chưa có dữ liệu trường học.")
        return
        
    user_uni = st.session_state.get("university", "")
    default_idx = uni_list.index(user_uni) if user_uni in uni_list else 0
    
    selected_uni = st.selectbox("1. Chọn trường Đại học", options=uni_list, index=default_idx)
    uni_courses = [c for c in all_courses if c.get('University') == selected_uni]
    
    if not uni_courses:
        st.warning(f"Chưa có môn học nào thuộc {selected_uni}.")
    else:
        course_opts = {}
        for c in uni_courses:
            code = c.get('CourseCode', '')
            name = c.get('CourseName', '')
            label = f"{code} - {name}" if code else name
            course_opts[label] = c
            
        selected_course_label = st.selectbox("2. Chọn môn học", options=list(course_opts.keys()))
        
        if st.button("Xác nhận thêm", use_container_width=True, type="primary"):
            selected_course = course_opts[selected_course_label]
            c_code = selected_course.get('CourseCode', '')
            c_name = selected_course.get('CourseName', '')
            c_id = selected_course.get('CourseID')
            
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
                    except:
                        pass
                finally:
                    cursor.close()
                    conn.close()
            except:
                pass
            
            if not success:
                try:
                    success = db.add_new_course_to_user(st.session_state.user_id, c_code, c_name)
                except Exception as e:
                    st.error(f"Lỗi truy vấn Database: {e}")
                    return

            if success:
                st.success(f"Đã thêm môn {c_name} thành công!")
                st.rerun() 
            else:
                st.error("Lỗi: Không thể lưu vào cơ sở dữ liệu.")

safe_username = urllib.parse.quote(st.session_state.username) if st.session_state.username else ""
safe_uni = urllib.parse.quote(st.session_state.university) if st.session_state.university else ""
base_user_params = f"&logged_in=true&username={safe_username}&user_id={st.session_state.user_id}&university={safe_uni}"

# ==========================================
# 5. SIDEBAR GIAO DIỆN CHUẨN
# ==========================================
with st.sidebar:
    display_name = st.session_state.username if st.session_state.username else "Guest user"
    uni_text = st.session_state.university if st.session_state.university else "+ Add your university or school"
    try: stats = db.get_user_stats(st.session_state.username) if st.session_state.username else {"uploads": 0, "upvotes": 0}
    except: stats = {"uploads": 0, "upvotes": 0}
    
    c1, c2 = st.columns([0.8, 4.2])
    with c1:
        st.markdown(f'<img src="https://ui-avatars.com/api/?name={display_name}&background=2f3f4f&color=fff&rounded=true&size=42" style="margin-top: 4px;">', unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div style='font-weight:700; font-size:16px; color:#0f172a; margin-bottom: 2px;'>{display_name}</div>", unsafe_allow_html=True)
        if st.button(uni_text, key="uni_btn_sidebar"):
            show_preview = False
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            if not st.session_state.logged_in: login_dialog()
            else: edit_profile_dialog()
            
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
            full_url = f"{page_url}{params}"
            
            st.markdown(f'''
            <a href="{full_url}" target="_self" style="text-decoration: none; display: block; color: inherit;">
                <div style="padding: 5px 14px; display: flex; align-items: center; gap: 12px; border-radius: 8px; cursor: pointer;">
                    <span class="material-symbols-outlined" style="color:{color}; font-size: 24px;">{icon_name}</span>
                    <span style="color: #0f172a; font-weight: 600; font-size: 15px;">{label}</span>
                </div>
            </a>
            ''', unsafe_allow_html=True)
            
            st.markdown(f"<div class='menu-desc'>{desc}</div>", unsafe_allow_html=True)
            st.markdown("<hr style='margin: 0 10px 10px 10px; border-color: #f1f5f9;'>", unsafe_allow_html=True)

        render_popover_item("pages/8_Upload.py", "Upload", ":material/cloud_upload:", "Contribute to the community and earn premium", "#74b5d3")
        render_popover_item("pages/3_Ask_AI.py", "AI question", ":material/forum:", "Ask a study question and get an answer in seconds", "#d8b4fe")
        
    st.write("<div style='height: 5px;'></div>", unsafe_allow_html=True)
    
    st.page_link("main.py", label="Home", icon=":material/home:")
    if os.path.exists("pages/1_My_Library.py"): st.page_link("pages/1_My_Library.py", label="My Library", icon=":material/local_library:")
    st.page_link("pages/3_Ask_AI.py", label="Ask AI", icon=":material/forum:")
    
    with st.expander("Recent", icon=":material/schedule:"):
        if not st.session_state.recent_docs:
            st.markdown("<div style='color: #64748b; font-size: 14px; padding-left: 12px;'>No recent items yet</div>", unsafe_allow_html=True)
        else:
            for r_doc in st.session_state.recent_docs:
                r_id = str(r_doc.get('DocumentID', r_doc.get('DocID', r_doc.get('ID', ''))))
                r_title = r_doc.get('Title', 'Untitled')
                st.markdown(f"""
                <a href="?preview_id={r_id}{base_user_params}" target="_self" class="recent-item">
                    <span class="material-symbols-outlined">description</span>
                    <span class="recent-title">{r_title}</span>
                </a>
                """, unsafe_allow_html=True)
    
    st.markdown("<div style='font-size: 13px; color: #64748b; margin: 15px 0 8px 14px; font-weight: 500;'>My Library</div>", unsafe_allow_html=True)
    
    with st.expander("Courses", icon=":material/folder:"):
        try: courses = db.get_user_courses(st.session_state.user_id)
        except: courses = []
        if not courses:
            st.write("No courses yet")
        else:
            for c in courses:
                if st.button(
                    f"📘 {c['CourseCode']} - {c['CourseName']}", 
                    key=f"course_{c['CourseID']}"
                ):
                    if "preview_id" in st.query_params:
                        del st.query_params["preview_id"]
                    st.session_state.selected_course = c['CourseID']
                    # 🔥 SỬA DÒNG NÀY Ở ĐÂY ĐỂ CHUYỂN SANG MY LIBRARY THAY VÌ RERUN HOẶC MAIN.PY
                    st.switch_page("pages/1_My_Library.py")

        # 🔥 Thêm Nút "Add Courses" ở thanh Sidebar
        st.markdown('<div class="sidebar-add-course-btn"></div>', unsafe_allow_html=True)
        if st.button("+ Add Courses", use_container_width=True, key="add_course_sidebar_btn"):
            if not st.session_state.logged_in:
                login_dialog()
            else:
                add_course_popup()

    st.write("<br>", unsafe_allow_html=True)
    if st.session_state.logged_in:
        if st.button("🚪 Log out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.recent_docs = []
            st.query_params.clear() 
            st.rerun()

# ==========================================
# 6. LOGIC XỬ LÝ KHI CLICK XEM TRƯỚC VÀ LƯU RECENT (JSON)
# ==========================================
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    
    selected_doc = next((d for d in st.session_state.recent_docs if str(d.get('DocumentID', '')) == p_id), None)
    
    if not selected_doc:
        try: docs = db.get_documents_paginated(limit=1000)
        except: docs = []
        selected_doc = next((d for d in docs if str(d.get('DocumentID', '')) == p_id), None)
    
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
            except Exception as e:
                pass
        
        preview_document_dialog(selected_doc)
    else:
        st.toast("Không tìm thấy thông tin tài liệu!")
        del st.query_params["preview_id"]

# ==========================================
# 7. NỘI DUNG CHÍNH - ASK AI
# ==========================================
questions = {
    "Làm thế nào để tìm kiếm tài liệu?":
        "Bạn có thể nhập từ khóa vào thanh tìm kiếm để tìm tài liệu theo môn học hoặc chủ đề.",
    "Cách tải tài liệu về máy?":
        "Sau khi mở tài liệu, nhấn nút 'Tải xuống' để lưu file về thiết bị của bạn.",
    "Làm sao để upload tài liệu mới?":
        "Vào mục Upload, chọn file tài liệu và điền thông tin mô tả trước khi đăng tải.",
    "Làm sao để xem tài liệu gần đây?":
        "Mở mục Recent ở sidebar để xem các tài liệu bạn đã xem gần đây.",
    "Cách tìm tài liệu theo môn học?":
        "Bạn có thể chọn Course hoặc nhập tên môn học vào thanh tìm kiếm.",
    "Làm sao để xem trước file PDF?":
        "Nhấn vào tài liệu và hệ thống sẽ mở chế độ xem trước PDF trực tiếp trên web.",
    "Tài liệu của tôi được lưu ở đâu?":
        "Các tài liệu đã upload sẽ nằm trong thư viện cá nhân của bạn.",
    "Làm sao để chỉnh sửa thông tin cá nhân?":
        "Nhấn vào tên người dùng ở sidebar để cập nhật trường học hoặc thông tin cá nhân.",
    "Cách sử dụng Ask AI?":
        "Bạn có thể chọn câu hỏi mẫu để AI hỗ trợ nhanh chóng.",
    "Làm sao để tìm tài liệu bảo mật mạng?":
        "Nhập các từ khóa như TLS, Firewall, Pentest hoặc Security vào ô tìm kiếm."
}

st.markdown("""
<div class="main-title">
    🤖 Ask AI
</div>
""", unsafe_allow_html=True)

col_reset1, col_reset2, col_reset3 = st.columns([4,2,4])

with col_reset2:
    if st.button("🔄 Reset Chat"):
        st.session_state.chat_history = []
        st.rerun()

for item in st.session_state.chat_history:
    # USER
    st.markdown(f"""
    <div class="user-wrap">
        <div class="user-msg">
            {item["question"]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # BOT
    st.markdown(f"""
    <div class="bot-wrap">
        <div class="bot-msg">
            {item["answer"]}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("### 📌 Chọn câu hỏi:")

col1, col2 = st.columns(2)
question_list = list(questions.items())

for i, (question, answer) in enumerate(question_list):
    with col1 if i % 2 == 0 else col2:
        if st.button(question, key=question):
            st.session_state.chat_history.append({
                "question": question,
                "answer": answer
            })
            st.rerun()