import streamlit as st
import os
import sys
import urllib.parse
import json
import base64

# Trỏ đường dẫn ra thư mục gốc để import db
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db

# ==========================================
# 1. CẤU HÌNH TRANG & BIẾN BẢO VỆ
# ==========================================
st.set_page_config(page_title="University | Hệ thống Tài liệu", page_icon="🏫", layout="wide", initial_sidebar_state="expanded")

show_preview = True 
USER_DATA_DIR = "user_data"

# ==========================================
# 2. KHỞI TẠO & PHỤC HỒI SESSION
# ==========================================
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'username' not in st.session_state: st.session_state.username = ""
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'university' not in st.session_state: st.session_state.university = ""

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
        except: pass

# LẤY TÊN TRƯỜNG TỪ URL (Mặc định nếu không có)
uni_name = st.query_params.get("uni", "Học viện Công nghệ Bưu chính Viễn thông")

# ==========================================
# 3. CSS CHUẨN UI/UX (ĐỒNG BỘ HỆ THỐNG)
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    .stApp, p, div, h1, h2, h3, h4, h5, h6, a, button, input, label, span { font-family: 'Inter', sans-serif; }
    .material-symbols-outlined {
        font-family: 'Material Symbols Outlined' !important;
        vertical-align: middle;
    }

    /* SIDEBAR CSS */
    [data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarHeader"] { display: none !important; }
    section[data-testid="stSidebar"] { display: block !important; width: 280px !important; background-color: #ffffff !important; border-right: 1px solid #e2e8f0 !important; }
    
    [data-testid="stHeader"], [data-testid="stToolbar"], .stAppDeployButton { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }

    /* MENU SIDEBAR */
    [data-testid="stSidebar"] button[kind="secondary"] { background: transparent !important; border: none !important; color: #3b82f6 !important; text-align: left !important; justify-content: flex-start !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; justify-content: center !important; margin: 15px 0 !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { font-weight: 400 !important; font-size: 16px !important; margin: 0 !important; }
    
    /* LINK PAGE CSS */
    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background-color: transparent !important; border: none !important; box-shadow: none !important; }
    a[data-testid="stPageLink-NavLink"] p { color: #475569 !important; font-weight: 500 !important; font-size: 15px !important; }
    a[data-testid="stPageLink-NavLink"]:hover { background-color: #f1f5f9 !important; }
    
    /* EXPANDER CSS */
    div[data-testid="stExpander"], div[data-testid="stExpander"] details { border: none !important; background: transparent !important; box-shadow: none !important; }
    div[data-testid="stExpander"] details summary { padding: 8px 12px !important; border-radius: 8px !important; margin-bottom: 2px !important; border: none !important; outline: none !important; }
    div[data-testid="stExpander"] details summary:hover { background-color: #f1f5f9 !important; }
    div[data-testid="stExpander"] details summary p { font-size: 15px !important; font-weight: 500 !important; color: #475569 !important; margin-bottom: 0 !important; }
    div[data-testid="stExpander"] details summary svg { color: #475569 !important; }
    div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] { padding-left: 10px !important; padding-right: 10px !important; padding-top: 0 !important; font-size: 14px !important; color: #64748b !important; border: none !important; }

    [data-testid="stPopoverBody"] { border-radius: 16px !important; box-shadow: 0 10px 30px rgba(0,0,0,0.1) !important; width: 340px !important; border: 1px solid #e2e8f0 !important; padding: 16px 8px !important;}
    .menu-desc { font-size: 13px; color: #64748b; margin-top: -12px; margin-bottom: 16px; margin-left: 42px; line-height: 1.4; padding-right: 10px; }

    .block-container { padding-top: 1.5rem !important; max-width: 1300px; }
    
    /* RECENT ITEMS */
    .recent-item { text-decoration: none; display: flex; align-items: flex-start; gap: 10px; margin-bottom: 6px; padding: 8px 12px; border-radius: 8px; transition: 0.2s; }
    .recent-item:hover { background-color: #f1f5f9; }
    .recent-item .recent-title { color: #475569; font-size: 14px; font-weight: 500; }

    /* UNIVERSITY PAGE SPECIFIC */
    .course-card {
        display: flex; align-items: flex-start; gap: 12px; padding: 15px; border-radius: 12px;
        transition: 0.2s; cursor: pointer; border: 1px solid transparent;
    }
    .course-card:hover { background: #f1f5f9; border-color: #e2e8f0; }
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
            else: st.error("Sai tài khoản!")

@st.dialog("Choose University")
def edit_profile_dialog():
    try:
        universities = db.get_universities()
        uni_options = {u["UniversityName"]: u["UniversityID"] for u in universities}
    except: uni_options = {"ptit": 1, "ftu": 2, "hust": 3}
    selected_uni = st.selectbox("Select your university", options=list(uni_options.keys()) if uni_options else ["No universities"])
    if st.button("Save University", type="primary", use_container_width=True):
        if uni_options and selected_uni != "No universities":
            try: db.update_user_university(st.session_state.user_id, uni_options[selected_uni])
            except: pass
            st.session_state.university = selected_uni
            st.query_params["university"] = st.session_state.university 
        st.success("Cập nhật thành công!")
        st.rerun()

@st.dialog("Xem trước tài liệu", width="large")
def preview_document_dialog(doc):
    st.subheader(doc.get('Title', 'Untitled'))
    file_path = doc.get('FilePath', '') 
    if file_path and os.path.exists(file_path) and file_path.lower().endswith('.pdf'):
        with open(file_path, "rb") as f:
            base64_pdf = base64.b64encode(f.read()).decode('utf-8')
        st.markdown(f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600px" style="border: 1px solid #cbd5e1; border-radius: 8px;"></iframe>', unsafe_allow_html=True)
    else:
        st.info("Tài liệu này không hỗ trợ xem trước trên nền tảng. Vui lòng tải xuống để xem.")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Đóng", use_container_width=True):
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            st.rerun()
    with col2:
        if file_path and os.path.exists(file_path):
            with open(file_path, "rb") as f:
                st.download_button("Tải xuống / Chi tiết", data=f, file_name=os.path.basename(file_path), type="primary", use_container_width=True, icon=":material/download:")
        else:
            st.button("Tải xuống / Chi tiết", type="primary", use_container_width=True, disabled=True, icon=":material/download:")

# ==========================================
# 5. SIDEBAR (ĐỒNG BỘ HỆ THỐNG)
# ==========================================
safe_username = urllib.parse.quote(st.session_state.username) if st.session_state.username else ""
safe_uni_param = urllib.parse.quote(st.session_state.university) if st.session_state.university else ""
base_user_params = f"&logged_in=true&username={safe_username}&user_id={st.session_state.user_id}&university={safe_uni_param}"

with st.sidebar:
    display_name = st.session_state.username if st.session_state.username else "Guest user"
    uni_text = st.session_state.university if st.session_state.university else "+ Add your university or school"
    stats = db.get_user_stats(st.session_state.username) if st.session_state.username else {"uploads": 0, "upvotes": 0}
    
    c1, c2 = st.columns([0.8, 4.2])
    with c1: st.markdown(f'<img src="https://ui-avatars.com/api/?name={display_name}&background=2f3f4f&color=fff&rounded=true&size=42" style="margin-top:4px;">', unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div style='font-weight:700; font-size:16px; color:#0f172a; margin-bottom: 2px;'>{display_name}</div>", unsafe_allow_html=True)
        if st.button(uni_text, key="uni_sidebar"):
            show_preview = False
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
            st.markdown(f'''
            <a href="{page_url}{params}" target="_self" style="text-decoration: none; display: block; color: inherit;">
                <div style="padding: 5px 14px; display: flex; align-items: center; gap: 12px; border-radius: 8px; cursor: pointer;">
                    <span class="material-symbols-outlined" style="color:{color}; font-size: 24px;">{icon_name}</span>
                    <span style="color: #0f172a; font-weight: 600; font-size: 15px;">{label}</span>
                </div>
            </a>
            ''', unsafe_allow_html=True)
            st.markdown(f"<div class='menu-desc'>{desc}</div><hr style='margin: 0 10px 10px 10px; border-color: #f1f5f9;'>", unsafe_allow_html=True)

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
                r_id = str(r_doc.get('DocumentID', r_doc.get('DocID', r_doc.get('ID', ''))))
                r_title = r_doc.get('Title', 'Untitled')
                st.markdown(f"""
                <a href="main.py?preview_id={r_id}{base_user_params}" target="_self" class="recent-item">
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
                if st.button(f"📘 {c['CourseCode']} - {c['CourseName']}", key=f"course_{c['CourseID']}"):
                    st.session_state.selected_course = c['CourseID']
                    st.switch_page("main.py")

    st.write("<br>", unsafe_allow_html=True)
    if st.session_state.logged_in:
        if st.button("🚪 Log out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.recent_docs = []
            st.query_params.clear() 
            st.rerun()

# ==========================================
# 6. NỘI DUNG CHÍNH - UNIVERSITY PAGE
# ==========================================

# TOP SEARCH BAR
top_search, top_links, top_rec, top_btn = st.columns([4, 2, 1.8, 1], vertical_alignment="center")
with top_search:
    q = st.text_input("Search", placeholder="Search for courses or documents", label_visibility="collapsed")
    if q:
        st.session_state.search_query = q
        st.switch_page("pages/9_Search.py")
with top_links:
    st.markdown('<div style="display: flex; gap: 30px; justify-content: center;"><a href="#" style="color: #475569; text-decoration: none; font-weight: 600; font-size: 15px;">University</a><a href="#" style="color: #475569; text-decoration: none; font-weight: 600; font-size: 15px;">High School</a></div>', unsafe_allow_html=True)
with top_rec:
    st.markdown('<div style="border: 1px solid #e2e8f0; background: white; color: #0f172a; padding: 8px 16px; border-radius: 50px; display: inline-flex; align-items: center; gap: 8px; font-weight: 600; font-size: 14px; float: right; cursor: pointer;"><span class="material-symbols-outlined" style="color: #ef4444; font-size: 18px;">mic</span> Record class</div>', unsafe_allow_html=True)
with top_btn:
    if not st.session_state.logged_in and st.button("Sign in", type="primary", use_container_width=True):
        show_preview = False
        login_dialog()

# HERO BANNER (STUDOCU STYLE)
hero_html = (
    f'<div style="position: relative; background-color: #2a0a1f; border-radius: 20px; padding: 60px 40px; overflow: hidden; margin-top: 10px; margin-bottom: 30px;">'
    f'<div style="position: absolute; top: -50px; right: -20px; width: 350px; height: 350px; background: #d8b4fe; border-radius: 50%; opacity: 0.6;"></div>'
    f'<div style="position: absolute; bottom: -80px; right: 10%; width: 300px; height: 200px; background: #e879f9; border-radius: 50%; opacity: 0.5;"></div>'
    f'<div style="position: absolute; top: -20px; left: -50px; width: 250px; height: 400px; background: #d9f99d; border-radius: 50%; opacity: 0.8;"></div>'
    f'<div style="position: relative; z-index: 10;">'
    f'<div style="color: #3b82f6; font-size: 14px; margin-bottom: 10px; font-weight:600;">University › <span style="color:#94a3b8;">{uni_name}</span></div>'
    f'<h1 style="color: white; font-size: 36px; font-weight: 800; margin-bottom: 30px;">{uni_name}</h1>'
    f'<div style="background: white; padding: 6px 20px; border-radius: 50px; display: flex; align-items: center; max-width: 800px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">'
    f'<input type="text" placeholder="Search for courses in this university" style="border: none; outline: none; width: 100%; padding: 10px 0; font-size: 16px;">'
    f'<span class="material-symbols-outlined" style="color: #64748b;">search</span>'
    f'</div>'
    f'</div>'
    f'</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)


# =========================================================
# LỌC MÔN HỌC (COURSES) CHUẨN THEO TRƯỜNG TỪ CƠ SỞ DỮ LIỆU
# =========================================================
try:
    all_courses = db.get_user_courses(None) # Lấy toàn bộ môn
    uni_courses = [c for c in all_courses if c.get('University') == uni_name]
except:
    uni_courses = []

# BỘ LỌC THÔNG MINH - NẾU DATABASE CHƯA CÓ THÌ TỰ ĐỘNG GIẢ LẬP THEO TỪ KHÓA TÊN TRƯỜNG
if not uni_courses:
    if "Ngoại thương" in uni_name:
        uni_courses = [
            {"CourseID": 9, "CourseName": "Kinh tế chính trị", "CourseCode": "KTC101"}, {"CourseID": 10, "CourseName": "Triết học Mác Lênin", "CourseCode": "TRI114"},
            {"CourseID": 11, "CourseName": "Kinh tế vi mô", "CourseCode": "KTE201"}, {"CourseID": 12, "CourseName": "Kinh tế Vĩ Mô", "CourseCode": "KTE203"}
        ]
    elif "Bưu chính Viễn thông" in uni_name:
        uni_courses = [
            {"CourseID": 5, "CourseName": "Cơ sở dữ liệu", "CourseCode": "BAS1103"}, {"CourseID": 6, "CourseName": "Giải tích 1", "CourseCode": "BAS1210"},
            {"CourseID": 7, "CourseName": "Lập trình Python", "CourseCode": "BAS1300"}, {"CourseID": 8, "CourseName": "Lý Thuyết Thông Tin", "CourseCode": "BAS1111"}
        ]
    else:
        uni_courses = [
            {"CourseID": 1, "CourseName": "Nhập môn", "CourseCode": "NM101"}
        ]

st.markdown(f"<h2 style='font-size: 26px; font-weight: 700; color: #0f172a; margin-bottom: 20px;'>Courses ({len(uni_courses)})</h2>", unsafe_allow_html=True)

col_main, col_spacer, col_side = st.columns([2.8, 0.2, 1])

safe_uname = urllib.parse.quote(uni_name)

with col_main:
    if not uni_courses:
        st.info(f"Trường {uni_name} hiện chưa có khóa học nào được đăng tải.")
    else:
        # LƯỚI KHÓA HỌC BỌC LINK TRUYỀN THÊM COURSE_ID VÀO TRANG COURSE
        grid_html = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; padding-bottom:50px;">'
        for c in uni_courses:
            name = c.get('CourseName', '')
            code = c.get('CourseCode', '')
            c_id = c.get('CourseID', '')
            
            safe_cname = urllib.parse.quote(name)
            safe_ccode = urllib.parse.quote(code)
            
            link = f"Course?uni={safe_uname}&course_id={c_id}&course={safe_cname}&code={safe_ccode}{base_user_params}"
            
            grid_html += (
                f'<a href="{link}" target="_self" style="text-decoration:none; color:inherit;">'
                f'<div style="display: flex; align-items: flex-start; gap: 12px; cursor: pointer; padding: 12px; border-radius: 12px; transition: 0.2s;" onmouseover="this.style.background=\'#f8fafc\'" onmouseout="this.style.background=\'transparent\'">'
                f'<span class="material-symbols-outlined" style="color: #22c55e; font-size: 26px; margin-top:2px;">folder</span>'
                f'<div style="display:flex; flex-direction:column;">'
                f'<span style="color: #3b82f6; font-weight: 500; font-size: 16px; margin-bottom: 4px; line-height:1.4;">{name}</span>'
                f'<span style="color: #64748b; font-size: 13px;">{code}</span>'
                f'</div>'
                f'</div>'
                f'</a>'
            )
        grid_html += '</div>'
        st.markdown(grid_html, unsafe_allow_html=True)

with col_side:
    side_html = (
        '<div style="border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; background: white; box-shadow:0 1px 3px rgba(0,0,0,0.05);">'
        '<div style="color: #0f172a; font-size: 18px; font-weight: 700; margin-bottom: 25px;">Content categories</div>'
        '<div style="margin-bottom: 16px;">'
        '<div style="color: #64748b; font-size: 14px; margin-bottom: 4px;">Total documents</div>'
        '<div style="color: #0f172a; font-size: 20px; font-weight: 600;">188,878</div>'
        '<hr style="margin: 16px 0; border: none; border-top: 1px solid #e2e8f0;">'
        '</div>'
        '<div style="margin-bottom: 16px;">'
        '<div style="color: #64748b; font-size: 14px; margin-bottom: 4px;">Lecture notes</div>'
        '<div style="color: #0f172a; font-size: 18px; font-weight: 600;">63,477</div>'
        '</div>'
        '</div>'
    )
    st.markdown(side_html, unsafe_allow_html=True)

# XỬ LÝ PREVIEW TÀI LIỆU NẾU CÓ
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    selected_doc = next((d for d in st.session_state.recent_docs if str(d.get('DocumentID', '')) == p_id), None)
    if selected_doc: preview_document_dialog(selected_doc)