import streamlit as st
import os
import sys
import urllib.parse
import json
import base64

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db

# ==========================================
# 1. CẤU HÌNH TRANG & BIẾN BẢO VỆ
# ==========================================
st.set_page_config(page_title="Course | Hệ thống Tài liệu", page_icon="📘", layout="wide", initial_sidebar_state="expanded")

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

# LẤY PARAM TỪ URL
uni_name = st.query_params.get("uni", "University")
course_name = st.query_params.get("course", "Course Name")
course_code = st.query_params.get("code", "")
course_id_str = st.query_params.get("course_id", "")

# ==========================================
# 3. LỌC TÀI LIỆU CHUẨN XÁC THEO COURSE ID
# ==========================================
docs = []
try:
    # Lấy toàn bộ tài liệu về để Python tự lọc (Tránh lỗi DB)
    all_docs = db.get_documents_paginated(limit=10000)
    
    if course_id_str:
        # Nhặt ra CHỈ những tài liệu thuộc đúng CourseID
        docs = [d for d in all_docs if str(d.get('CourseID')) == str(course_id_str)]
except:
    pass

doc_count = len(docs)

# ==========================================
# 4. CSS CHUẨN UI/UX
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    .stApp, p, div, h1, h2, h3, h4, h5, h6, a, button, input, label, span { font-family: 'Inter', sans-serif; }
    .material-symbols-outlined { font-family: 'Material Symbols Outlined' !important; vertical-align: middle; }

    /* SIDEBAR CSS */
    [data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarHeader"] { display: none !important; }
    section[data-testid="stSidebar"] { display: block !important; width: 280px !important; background-color: #ffffff !important; border-right: 1px solid #e2e8f0 !important; }
    [data-testid="stHeader"], [data-testid="stToolbar"], .stAppDeployButton { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }

    [data-testid="stSidebar"] button[kind="secondary"] { background: transparent !important; border: none !important; color: #3b82f6 !important; text-align: left !important; justify-content: flex-start !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; justify-content: center !important; margin: 15px 0 !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { font-weight: 400 !important; font-size: 16px !important; margin: 0 !important; }
    
    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background-color: transparent !important; border: none !important; box-shadow: none !important; }
    a[data-testid="stPageLink-NavLink"] p { color: #475569 !important; font-weight: 500 !important; font-size: 15px !important; }
    a[data-testid="stPageLink-NavLink"]:hover { background-color: #f1f5f9 !important; }
    
    .block-container { padding-top: 1.5rem !important; max-width: 1300px; }
    
    /* RECENT ITEMS */
    .recent-item { text-decoration: none; display: flex; align-items: flex-start; gap: 10px; margin-bottom: 6px; padding: 8px 12px; border-radius: 8px; transition: 0.2s; }
    .recent-item:hover { background-color: #f1f5f9; }
    .recent-item .recent-title { color: #475569; font-size: 14px; font-weight: 500; }
    
    /* ĐÃ BỔ SUNG LẠI CSS XÓA VIỀN EXPANDER Ở ĐÂY */
    div[data-testid="stExpander"], div[data-testid="stExpander"] details { border: none !important; background: transparent !important; box-shadow: none !important; }
    div[data-testid="stExpander"] details summary { padding: 8px 12px !important; border-radius: 8px !important; margin-bottom: 2px !important; border: none !important; outline: none !important; }
    div[data-testid="stExpander"] details summary:hover { background-color: #f1f5f9 !important; }
    div[data-testid="stExpander"] details summary p { font-size: 15px !important; font-weight: 500 !important; color: #475569 !important; margin-bottom: 0 !important; }
    div[data-testid="stExpander"] details summary svg { color: #475569 !important; }
    div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] { padding-left: 10px !important; padding-right: 10px !important; padding-top: 0 !important; font-size: 14px !important; color: #64748b !important; border: none !important; }

    /* CARD TÀI LIỆU TRENDING */
    .doc-mini-card { min-width: 220px; width: 220px; display: flex; flex-direction: column; cursor: pointer; }
    .doc-mini-thumb { background-color: #ffffff; height: 160px; border-radius: 12px; display: flex; justify-content: center; align-items: center; position: relative; border: 1px solid #e2e8f0; margin-bottom: 12px; transition: 0.2s; }
    .doc-mini-thumb:hover { border-color: #3b82f6; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    .page-badge { display: block !important; position: absolute; bottom: 8px; right: 8px; background: #f8fafc; padding: 2px 8px; border-radius: 8px; font-size: 12px; font-weight: 700; color: #64748b; border: 1px solid #e2e8f0; }
    .doc-mini-title { font-size: 14px; font-weight: 600; color: #3b82f6; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-bottom: 4px;}
    .doc-mini-title:hover { text-decoration: underline; }
    .doc-mini-meta { font-size: 12px; color: #94a3b8; margin-bottom: 8px; }
    .doc-mini-rating { font-size: 12px; font-weight: 700; color: #22c55e; display: flex; align-items: center;}
    .horizontal-scroll { display: flex; overflow-x: auto; gap: 16px; padding-bottom: 20px; scrollbar-width: none; }
    .horizontal-scroll::-webkit-scrollbar { display: none; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 5. DIALOGS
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
# 6. SIDEBAR
# ==========================================
safe_username = urllib.parse.quote(st.session_state.username) if st.session_state.username else ""
safe_uni_param = urllib.parse.quote(st.session_state.university) if st.session_state.university else ""
base_user_params = f"&logged_in=true&username={safe_username}&user_id={st.session_state.user_id}&university={safe_uni_param}"

with st.sidebar:
    display_name = st.session_state.username if st.session_state.username else "Guest user"
    uni_text = st.session_state.university if st.session_state.university else "+ Add your university or school"
    try: stats = db.get_user_stats(st.session_state.username) if st.session_state.username else {"uploads": 0, "upvotes": 0}
    except: stats = {"uploads": 0, "upvotes": 0}
    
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
                
                # Đảm bảo preview_id mang theo cả dữ liệu course để khi reload không bị mất ngữ cảnh
                doc_link = f"?preview_id={r_id}&uni={urllib.parse.quote(uni_name)}&course={urllib.parse.quote(course_name)}&code={urllib.parse.quote(course_code)}&course_id={course_id_str}{base_user_params}"
                st.markdown(f"""
                <a href="{doc_link}" target="_self" class="recent-item">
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
                    
    with st.expander("Projects", icon=":material/view_list:"):
        st.write("No projects yet")

    st.write("<br>", unsafe_allow_html=True)
    if st.session_state.logged_in and st.button("🚪 Log out", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.recent_docs = []
        st.query_params.clear() 
        st.rerun()

# ==========================================
# 7. NỘI DUNG CHÍNH - COURSE PAGE
# ==========================================

# TOP SEARCH BAR
top_search, top_links, top_rec, top_btn = st.columns([4, 2, 1.8, 1], vertical_alignment="center")
with top_search:
    q = st.text_input("Search", placeholder="Search for courses, quizzes, or documents", label_visibility="collapsed")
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

course_display_title = f"{course_name} ({course_code})" if course_code else course_name

# HERO BANNER XANH LÁ CHỨA SỐ LƯỢNG DOCUMENTS THỰC TẾ
hero_html = (
    f'<div style="background-color: #ecfccb; padding: 40px; border-radius: 16px; margin-bottom: 30px; margin-top: 10px;">'
    f'<div style="color: #3b82f6; font-size: 14px; margin-bottom: 10px; display:flex; align-items:center; gap:5px;">'
    f'<a href="10_University?uni={urllib.parse.quote(uni_name)}{base_user_params}" style="color:#3b82f6; text-decoration:none;">University</a>'
    f'<span class="material-symbols-outlined" style="font-size:16px;">chevron_right</span>'
    f'<a href="10_University?uni={urllib.parse.quote(uni_name)}{base_user_params}" style="color:#3b82f6; text-decoration:none;">{uni_name}</a>'
    f'<span class="material-symbols-outlined" style="font-size:16px;">chevron_right</span>'
    f'<span style="color:#64748b;">{course_name}</span>'
    f'</div>'
    f'<div style="display: flex; align-items: center; gap: 20px; margin-bottom: 20px;">'
    f'<span class="material-symbols-outlined" style="font-size: 60px; color: #22c55e;">folder</span>'
    f'<div>'
    f'<h1 style="margin: 0; font-size: 32px; color: #0f172a;">{course_display_title}</h1>'
    f'<div style="display: flex; gap: 15px; color: #475569; font-size: 14px; margin-top: 10px;">'
    f'<span style="display:flex; align-items:center; gap:4px;"><span class="material-symbols-outlined" style="font-size:16px;">description</span> {doc_count} documents</span>'
    f'<span style="display:flex; align-items:center; gap:4px;"><span class="material-symbols-outlined" style="font-size:16px;">forum</span> 63 questions</span>'
    f'<span style="display:flex; align-items:center; gap:4px;"><span class="material-symbols-outlined" style="font-size:16px;">quiz</span> 85 quizzes</span>'
    f'<span style="display:flex; align-items:center; gap:4px;"><span class="material-symbols-outlined" style="font-size:16px;">group</span> 1,237 students</span>'
    f'</div>'
    f'</div>'
    f'</div>'
    f'<div style="display: flex; justify-content: space-between; align-items: center;">'
    f'<div style="display: flex; gap: 10px;">'
    f'<button style="background: white; border: 1px solid #cbd5e1; border-radius: 20px; padding: 8px 20px; font-weight: 600; color: #0f172a; display: flex; align-items: center; gap: 6px; cursor:pointer;"><span class="material-symbols-outlined" style="font-size:18px;">add</span> Follow</button>'
    f'<button style="background: #0f172a; border: 1px solid #0f172a; border-radius: 20px; padding: 8px 20px; font-weight: 600; color: white; display: flex; align-items: center; gap: 6px; cursor:pointer;"><span class="material-symbols-outlined" style="font-size:18px;">assignment</span> Practice exam</button>'
    f'<button style="background: white; border: 1px solid #cbd5e1; border-radius: 20px; padding: 8px 20px; font-weight: 600; color: #0f172a; display: flex; align-items: center; gap: 6px; cursor:pointer;"><span class="material-symbols-outlined" style="font-size:18px;">share</span> Share</button>'
    f'</div>'
    f'<div style="background: white; padding: 8px 20px; border-radius: 50px; display: flex; align-items: center; width: 350px; border: 1px solid #cbd5e1;">'
    f'<input type="text" placeholder="Find in {course_name}" style="border: none; outline: none; width: 100%; font-size: 14px;">'
    f'<span class="material-symbols-outlined" style="color: #64748b;">search</span>'
    f'</div>'
    f'</div>'
    f'</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

# =========================================================
# LỌC TÀI LIỆU (TRENDING DOCUMENTS CHỈ HIỆN CỦA MÔN ĐÓ)
# =========================================================
st.markdown(f"<h2 style='font-size: 24px; font-weight: 700; color: #0f172a; margin-bottom: 20px;'>Trending</h2>", unsafe_allow_html=True)

if not docs:
    st.markdown(f"""
    <div style="background-color: #eff6ff; border-radius: 8px; padding: 16px; color: #1e3a8a; display: flex; align-items: center; gap: 8px; font-size: 14px;">
        <span style="font-size: 20px;">📚</span>
        <span>Hiện chưa có tài liệu nào cho môn <b>{course_name}</b>. Hãy là người đầu tiên upload tài liệu cho môn này nhé!</span>
    </div>
    """, unsafe_allow_html=True)
else:
    tags = ["Practice materials", "Tutorial work", "Lecture notes", "Summaries"]
    html_cards = "<div class='horizontal-scroll'>"
    for idx, d in enumerate(docs):
        doc_id = str(d.get('DocumentID', idx))
        mock_pages = len(d.get('Title', '')) % 30 + 5 
        mock_likes = int((float(d.get('AvgRating', 0)) / 5) * 100) if d.get('AvgRating') else 100
        mock_votes = d.get('RatingCount', 0)
        if mock_votes == 0: mock_votes = (idx * 17) % 150 + 40
        
        category = d.get('CategoryName', tags[idx % len(tags)])
        title = d.get('Title', 'Untitled')
        
        # Link gài preview_id kèm theo các param cũ để giữ nguyên trang khi tắt Preview
        card_link = f"?preview_id={doc_id}&uni={urllib.parse.quote(uni_name)}&course={urllib.parse.quote(course_name)}&code={urllib.parse.quote(course_code)}&course_id={course_id_str}{base_user_params}"
        
        card = (
            f'<a href="{card_link}" target="_self" style="text-decoration: none; color: inherit; display: block;">'
            f'<div class="doc-mini-card">'
            f'<div class="doc-mini-thumb">'
            f'<span class="material-symbols-outlined" style="font-size: 70px; color: #cbd5e1;">description</span>'
            f'<div class="page-badge">{mock_pages}</div>'
            f'</div>'
            f'<div class="doc-mini-title" title="{title}">{title}</div>'
            f'<div class="doc-mini-meta">{category}</div>'
            f'<div class="doc-mini-rating">'
            f'<span class="material-symbols-outlined" style="font-size: 16px; margin-right: 4px;">thumb_up</span> {mock_likes}% <span style="color: #94a3b8; font-weight: 500; margin-left: 4px;">({mock_votes})</span>'
            f'</div>'
            f'</div>'
            f'</a>'
        )
        html_cards += card
    html_cards += "</div>"
    st.markdown(html_cards, unsafe_allow_html=True)

# XỬ LÝ PREVIEW TÀI LIỆU NẾU CÓ
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    
    current_docs = docs if 'docs' in locals() else []
    all_available_docs = current_docs + st.session_state.recent_docs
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
            except Exception as e: pass
        preview_document_dialog(selected_doc)
    else:
        st.toast("Không tìm thấy thông tin tài liệu!")
        del st.query_params["preview_id"]