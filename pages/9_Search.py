import streamlit as st
import os
import sys
import urllib.parse
import base64
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db

# ==========================================
# 1. CẤU HÌNH TRANG & THƯ MỤC DATA
# ==========================================
st.set_page_config(page_title="Search Results | Hệ thống Tài liệu", page_icon="🔍", layout="wide", initial_sidebar_state="expanded")

# BIẾN BẢO VỆ CHỐNG LỖI MỞ 2 DIALOG CÙNG LÚC
show_preview = True 

USER_DATA_DIR = "user_data"

# ==========================================
# KHỞI TẠO TẤT CẢ BIẾN TRƯỚC KHI DÙNG
# ==========================================
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'username' not in st.session_state: st.session_state.username = ""
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'university' not in st.session_state: st.session_state.university = ""
if 'search_query' not in st.session_state: st.session_state.search_query = ""

# Phục hồi session & Khởi tạo biến từ khóa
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
# 2. CSS CHUẨN UI/UX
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
    section[data-testid="stSidebar"] { display: block !important; width: 280px !important; min-width: 280px !important; max-width: 280px !important; transform: translateX(0px) !important; visibility: visible !important; background-color: #ffffff !important; border-right: 1px solid #e2e8f0 !important; position: relative !important; margin-left: 0px !important; }
    section[data-testid="stSidebar"] > div { display: block !important; width: 280px !important; visibility: visible !important; opacity: 1 !important; transform: translateX(0px) !important; }

    [data-testid="stHeader"] { display: none !important; }
    [data-testid="stToolbar"], .stAppDeployButton, [data-testid="stSkeleton"] { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }

    [data-testid="stSidebar"] button[kind="secondary"] { background-color: transparent !important; border: none !important; box-shadow: none !important; color: #3b82f6 !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; justify-content: flex-start !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; display: flex !important; justify-content: center !important; align-items: center !important; margin-top: 15px !important; margin-bottom: 15px !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { color: white !important; font-weight: 600 !important; font-size: 16px !important; }
    
    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background-color: transparent !important; border: none !important; box-shadow: none !important; }
    a[data-testid="stPageLink-NavLink"] p { color: #475569 !important; font-weight: 500 !important; font-size: 15px !important; }
    a[data-testid="stPageLink-NavLink"]:hover { background-color: #f1f5f9 !important; }
    a[aria-current="page"] { background-color: #f1f5f9 !important; }
    a[aria-current="page"] p { color: #0f172a !important; font-weight: 600 !important; }

    div[data-testid="stExpander"], div[data-testid="stExpander"] details { border: none !important; background: transparent !important; box-shadow: none !important; }
    div[data-testid="stExpander"] details summary { padding: 8px 12px !important; border-radius: 8px !important; margin-bottom: 2px !important; border: none !important; outline: none !important; }
    div[data-testid="stExpander"] details summary p { font-size: 15px !important; font-weight: 500 !important; color: #475569 !important; margin-bottom: 0 !important; }

    .block-container { padding-top: 1.5rem !important; padding-bottom: 3rem !important; max-width: 1300px; }
    div[data-baseweb="input"] { border-radius: 50px !important; border: 1px solid #e5e7eb !important; padding: 8px 20px !important; background-color: #f8fafc !important; }
    div[data-baseweb="input"]:focus-within { border-color: #3b82f6 !important; background-color: #ffffff !important; box-shadow: 0 0 0 1px #3b82f6 !important; }
    
    .recent-item { text-decoration: none; display: flex; align-items: flex-start; gap: 10px; margin-bottom: 6px; padding: 8px 12px; border-radius: 8px; transition: 0.2s; }
    .recent-item:hover { background-color: #f1f5f9; }
    .recent-item .material-symbols-outlined { color: #93c5fd; font-size: 18px; margin-top: 2px; }
    .recent-item .recent-title { color: #475569; font-size: 14px; font-weight: 500; line-height: 1.4; }
    .recent-item:hover .recent-title { color: #0f172a; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. DIALOGS CƠ BẢN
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
        # --- THAY ĐỔI Ở ĐÂY CHO FILE SEARCH ---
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

safe_username = urllib.parse.quote(st.session_state.username) if st.session_state.username else ""
safe_uni = urllib.parse.quote(st.session_state.university) if st.session_state.university else ""
base_user_params = f"&logged_in=true&username={safe_username}&user_id={st.session_state.user_id}&university={safe_uni}"

# ==========================================
# 4. HÀM HIỂN THỊ KẾT QUẢ TÌM KIẾM
# ==========================================
def render_search_results(results):
    if not results:
        st.warning("🥲 Không tìm thấy tài liệu nào khớp với từ khóa của bạn.")
        return

    st.markdown("""
    <div style="display: flex; gap: 30px; border-bottom: 1px solid #e2e8f0; margin-bottom: 20px; padding-bottom: 0;">
        <div style="color: #3b82f6; font-weight: 600; font-size: 16px; border-bottom: 3px solid #3b82f6; padding-bottom: 12px; margin-bottom: -2px; cursor: pointer;">All</div>
        <div style="color: #64748b; font-weight: 500; font-size: 16px; padding-bottom: 12px; cursor: pointer;">Courses</div>
    </div>
    
    <div style="margin-bottom: 20px;">
        <span style="border: 1px solid #e2e8f0; padding: 6px 16px; border-radius: 50px; font-size: 14px; color: #0f172a; font-weight: 500; display: inline-flex; align-items: center; gap: 6px; cursor: pointer;"><span class="material-symbols-outlined" style="font-size: 18px;">account_balance</span> University</span>
    </div>
    
    <div style="display: flex; gap: 15px; margin-bottom: 30px; overflow-x: auto; padding-bottom: 10px;">
        <div style="min-width: 280px; flex: 1; border: 1px solid #e2e8f0; border-radius: 12px; padding: 15px; background: white; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,0.02);">
            <div style="display: flex; align-items: center; gap: 8px; color: #22c55e; font-size: 13px; font-weight: 600; margin-bottom: 8px;"><span class="material-symbols-outlined" style="font-size: 16px;">folder</span> Course</div>
            <div style="font-weight: 600; color: #475569; font-size: 15px; margin-bottom: 15px;">Toán 8 THCS (Đại số 8)</div>
            <div style="color: #64748b; font-size: 13px; display: flex; align-items: center; gap: 6px;"><span class="material-symbols-outlined" style="font-size: 16px;">account_balance</span> Trường Trung Học Cơ Sở</div>
        </div>
        <div style="min-width: 280px; flex: 1; border: 1px solid #e2e8f0; border-radius: 12px; padding: 15px; background: white; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,0.02);">
            <div style="display: flex; align-items: center; gap: 8px; color: #22c55e; font-size: 13px; font-weight: 600; margin-bottom: 8px;"><span class="material-symbols-outlined" style="font-size: 16px;">folder</span> Course</div>
            <div style="font-weight: 600; color: #475569; font-size: 15px; margin-bottom: 15px;">Toán 12 (Đại số)</div>
            <div style="color: #64748b; font-size: 13px; display: flex; align-items: center; gap: 6px;"><span class="material-symbols-outlined" style="font-size: 16px;">account_balance</span> University of Economics HCMC</div>
        </div>
        <div style="min-width: 280px; flex: 1; border: 1px solid #e2e8f0; border-radius: 12px; padding: 15px; background: white; cursor: pointer; box-shadow: 0 1px 2px rgba(0,0,0,0.02);">
            <div style="display: flex; align-items: center; gap: 8px; color: #a855f7; font-size: 13px; font-weight: 600; margin-bottom: 8px;"><span class="material-symbols-outlined" style="font-size: 16px;">quiz</span> Quiz</div>
            <div style="font-weight: 600; color: #475569; font-size: 15px; margin-bottom: 15px;">De mau Dai so Edit - đề đại số tuyến tính</div>
            <div style="color: #64748b; font-size: 13px; display: flex; align-items: center; gap: 6px;"><span class="material-symbols-outlined" style="font-size: 16px;">folder</span> Đại số</div>
        </div>
    </div>

    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
        <span style="color: #64748b; font-size: 14px;">Sort by</span>
        <div style="border: 1px solid #e2e8f0; padding: 6px 12px; border-radius: 20px; font-size: 14px; font-weight: 500; color: #0f172a; display: flex; align-items: center; gap: 5px; cursor: pointer;">
            Most relevant <span class="material-symbols-outlined" style="font-size: 18px;">expand_more</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    html_results = ""
    tags = ["Practice materials", "Tutorial work", "Lecture notes", "Summaries"]
    
    for idx, d in enumerate(results):
        doc_id = str(d.get('DocumentID', idx))
        mock_pages = len(d.get('Title', '')) % 30 + 5
        mock_likes = int((float(d.get('AvgRating', 0)) / 5) * 100) if d.get('AvgRating') else 100
        mock_votes = d.get('RatingCount', 0)
        if mock_votes == 0: mock_votes = (idx * 13) % 150 + 20 
        
        category = d.get('CategoryName', 'Chung')
        title = d.get('Title', 'Untitled')
        doc_tag = tags[idx % len(tags)]

        card = (
            f'<a href="main?preview_id={doc_id}{base_user_params}" target="_self" style="text-decoration: none; color: inherit; display: block; margin-bottom: 16px;">'
            f'<div style="display: flex; gap: 20px; padding: 20px; border: 1px solid #e2e8f0; border-radius: 12px; background: white; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: 0.2s;" onmouseover="this.style.boxShadow=\'0 4px 12px rgba(0,0,0,0.08)\'; this.style.borderColor=\'#3b82f6\'" onmouseout="this.style.boxShadow=\'0 1px 3px rgba(0,0,0,0.05)\'; this.style.borderColor=\'#e2e8f0\'">'
            f'<div style="min-width: 90px; width: 90px; height: 110px; background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; display: flex; align-items: center; justify-content: center;">'
            f'<span class="material-symbols-outlined" style="font-size: 44px; color: #cbd5e1;">description</span>'
            f'</div>'
            f'<div style="flex: 1; display: flex; flex-direction: column; justify-content: center;">'
            f'<div style="color: #3b82f6; font-size: 16px; font-weight: 600; margin-bottom: 8px; display: flex; align-items: center; gap: 10px;">'
            f'{title}'
            f'<span style="background: #eff6ff; color: #2563eb; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; border: 1px solid #bfdbfe;">{doc_tag}</span>'
            f'</div>'
            f'<div style="color: #475569; font-size: 13px; display: flex; align-items: center; gap: 15px; margin-bottom: 12px;">'
            f'<span style="display: flex; align-items: center; gap: 6px;"><span class="material-symbols-outlined" style="font-size: 16px; color: #64748b;">folder</span> {category}</span>'
            f'<span style="display: flex; align-items: center; gap: 6px;"><span class="material-symbols-outlined" style="font-size: 16px; color: #64748b;">account_balance</span> Học viện Công nghệ Bưu chính Viễn thông</span>'
            f'</div>'
            f'<div style="color: #94a3b8; font-size: 13px; display: flex; align-items: center; gap: 15px;">'
            f'<span style="display: flex; align-items: center; gap: 4px;"><span class="material-symbols-outlined" style="font-size: 16px;">description</span> {mock_pages} pages</span>'
            f'<span style="display: flex; align-items: center; gap: 4px;"><span class="material-symbols-outlined" style="font-size: 16px;">calendar_today</span> 2024/2025</span>'
            f'</div>'
            f'</div>'
            f'<div style="color: #22c55e; font-weight: 700; display: flex; align-items: flex-start; gap: 5px; padding-top: 10px; font-size: 14px;">'
            f'<span class="material-symbols-outlined" style="font-size: 18px;">thumb_up</span> {mock_likes}% <span style="color: #94a3b8; font-weight: 500;">({mock_votes})</span>'
            f'</div>'
            f'</div>'
            f'</a>'
        )
        html_results += card
    st.markdown(html_results, unsafe_allow_html=True)


# ==========================================
# 5. SIDEBAR GIAO DIỆN CHUẨN
# ==========================================
with st.sidebar:
    display_name = st.session_state.username if st.session_state.username else "Guest user"
    uni_text = st.session_state.university if st.session_state.university else "+ Add your university or school"
    stats = db.get_user_stats(st.session_state.username) if st.session_state.username else {"uploads": 0, "upvotes": 0}
    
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

    if st.session_state.logged_in:
        if st.button("🚪 Log out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.recent_docs = []
            st.query_params.clear() 
            st.rerun()

# ==========================================
# 6. GIAO DIỆN TÌM KIẾM TRUNG TÂM
# ==========================================
st.markdown("""
<style>
    [data-testid="stMain"] { background-color: #ffffff !important; overflow-x: hidden !important; }
    .block-container { padding-top: 1.5rem !important; max-width: 1300px !important; }
    div[data-testid="stButton"] button[kind="primary"] { background-color: #22c55e !important; border-color: #22c55e !important; border-radius: 50px !important; padding: 4px 28px !important; font-weight: 700 !important; }
</style>
""", unsafe_allow_html=True)

# THIẾT KẾ TOP BAR
top_search, top_links, top_rec, top_btn = st.columns([4, 2, 1.8, 1], vertical_alignment="center")
with top_search:
    new_query = st.text_input("Search", value=st.session_state.search_query, placeholder="Ask a question or Search for study materials...", label_visibility="collapsed", key="search_page_input")
    if new_query != st.session_state.search_query:
        st.session_state.search_query = new_query
        st.rerun()
with top_links:
    st.markdown('<div style="display: flex; gap: 30px; justify-content: center;"><a href="#" style="color: #475569; text-decoration: none; font-weight: 600; font-size: 15px;">University</a><a href="#" style="color: #475569; text-decoration: none; font-weight: 600; font-size: 15px;">High School</a></div>', unsafe_allow_html=True)
with top_rec:
    st.markdown('<div style="border: 1px solid #e2e8f0; background: white; color: #0f172a; padding: 8px 16px; border-radius: 50px; display: inline-flex; align-items: center; gap: 8px; font-weight: 600; font-size: 14px; float: right; cursor: pointer;"><span class="material-symbols-outlined" style="color: #ef4444; font-size: 18px;">mic</span> Record class</div>', unsafe_allow_html=True)
with top_btn:
    if not st.session_state.logged_in:
        if st.button("Sign in", type="primary", use_container_width=True, key="signin_search_btn"):
            show_preview = False
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            login_dialog()

st.markdown("<hr style='margin-top: 10px; margin-bottom: 30px; border: none; border-bottom: 1px solid #e2e8f0;'>", unsafe_allow_html=True)

# XỬ LÝ LỖI BẤM DIALOG PREVIEW BỊ VĂNG
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    results_for_preview = db.get_documents_paginated(limit=50, offset=0, search_q=st.session_state.search_query, category_name="")
    selected_doc = next((d for d in results_for_preview if str(d.get('DocumentID', '')) == p_id), None)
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

if st.session_state.search_query:
    st.markdown(f"<h2 style='color: #0f172a; margin-bottom: 20px; font-weight: 700; font-size: 24px;'>Kết quả tìm kiếm cho: '{st.session_state.search_query}'</h2>", unsafe_allow_html=True)
    results = db.get_documents_paginated(limit=50, offset=0, search_q=st.session_state.search_query, category_name="")
    render_search_results(results)
else:
    st.info("Vui lòng nhập từ khóa để tìm kiếm tài liệu.")