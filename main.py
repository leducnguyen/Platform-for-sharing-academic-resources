import streamlit as st
import db
import os
import urllib.parse
import base64
import json

# ==========================================
# 1. CẤU HÌNH TRANG & THƯ MỤC DATA
# ==========================================
st.set_page_config(page_title="Home | Hệ thống Tài liệu", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

# BIẾN BẢO VỆ CHỐNG LỖI MỞ 2 DIALOG CÙNG LÚC
show_preview = True 

USER_DATA_DIR = "user_data"
if not os.path.exists(USER_DATA_DIR):
    os.makedirs(USER_DATA_DIR)

# ==========================================
# XỬ LÝ URL TÌM KIẾM (ĐIỀU HƯỚNG TỪ FORM HTML)
# ==========================================
if "search_q" in st.query_params:
    sq = st.query_params["search_q"]
    st.session_state.search_query = sq
    del st.query_params["search_q"]
    st.switch_page("pages/9_Search.py")

# ==========================================
# 2. CSS CHUẨN UI/UX
# ==========================================
st.markdown("""
<style>
    /* IMPORT FONTS */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    .stApp, p, div, h1, h2, h3, h4, h5, h6, a, button, input, label, span { font-family: 'Inter', sans-serif; }
    .material-symbols-outlined, span[class*="material-symbols"] {
        font-family: 'Material Symbols Outlined' !important;
        font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24 !important;
        vertical-align: middle;
    }

    /* ÉP SIDEBAR HIỆN LÊN VĨNH VIỄN */
    [data-testid="collapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarHeader"] { display: none !important; }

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

    [data-testid="stHeader"], [data-testid="stToolbar"], .stAppDeployButton, [data-testid="stSkeleton"], .stSpinner, .stProgress, [data-testid="stSidebarNav"] { display: none !important; }

    [data-testid="stSidebar"] button[kind="secondary"] { background-color: transparent !important; border: none !important; box-shadow: none !important; color: #3b82f6 !important; padding: 0 !important; margin-top: -10px !important; margin-bottom: 5px !important; height: auto !important; justify-content: flex-start !important; }
    [data-testid="stSidebar"] button[kind="secondary"] p, [data-testid="stSidebar"] button[kind="secondary"] span { font-size: 13px !important; font-weight: 400 !important; margin: 0 !important; line-height: 1.2 !important; white-space: nowrap !important; }
    [data-testid="stSidebar"] button[kind="secondary"]:hover { text-decoration: underline !important; background: transparent !important; }

    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] { background-color: #3b82f6 !important; color: white !important; border-radius: 50px !important; padding: 10px 0 !important; width: 100% !important; display: flex !important; justify-content: center !important; align-items: center !important; margin-top: 15px !important; margin-bottom: 15px !important; text-decoration: none !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"]:hover { background-color: #2563eb !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] p { color: white !important; font-weight: 600 !important; font-size: 16px !important; margin: 0 !important; }
    [data-testid="stSidebar"] div[data-testid="stPopover"] button[kind="secondary"] svg { display: none !important; }

    a[data-testid="stPageLink-NavLink"] { border-radius: 8px !important; padding: 8px 12px !important; margin-bottom: 2px !important; background-color: transparent !important; border: none !important; box-shadow: none !important; }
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

    .block-container { padding-top: 1.5rem !important; padding-bottom: 3rem !important; max-width: 1300px; }
    .section-title { font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 16px; margin-top: 10px; }
    
    /* INPUT STYLE KHI ĐÃ LOGGED IN */
    div[data-baseweb="input"] { border-radius: 50px !important; border: 1px solid #e5e7eb !important; padding: 8px 20px !important; background-color: #f8fafc !important; }
    div[data-baseweb="input"]:focus-within { border-color: #3b82f6 !important; background-color: #ffffff !important; box-shadow: 0 0 0 1px #3b82f6 !important; }
    div[data-testid="stTextInput"] input { font-size: 16px !important; color: #0f172a !important; }
    div[data-testid="stTextInput"] input::placeholder { color: #94a3b8 !important; }
    
    /* KHẮC PHỤC TRIỆT ĐỂ LỖI TRÀN CSS KHUNG SEARCH BẰNG KỸ THUẬT LOẠI TRỪ (NOT) */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(#search-card-hook),
    div[data-testid="stVerticalBlock"]:has(#search-card-hook):not(:has(.blob-1)) {
        background-color: white !important;
        border-radius: 20px !important;
        padding: 24px !important;
        max-width: 800px !important;
        margin: 40px auto !important;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1) !important;
        border: none !important;
        z-index: 10;
        position: relative;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:has(#search-card-hook) div[data-baseweb="input"],
    div[data-testid="stVerticalBlock"]:has(#search-card-hook):not(:has(.blob-1)) div[data-baseweb="input"] {
        background-color: #ffffff !important;
        box-shadow: 0 2px 10px rgba(0,0,0,0.02) !important;
    }
    
    .horizontal-scroll { display: flex; overflow-x: auto; gap: 16px; padding-bottom: 20px; scrollbar-width: none; }
    .horizontal-scroll::-webkit-scrollbar { display: none; }
    .doc-mini-card { min-width: 220px; width: 220px; display: flex; flex-direction: column; cursor: pointer; }
    .doc-mini-thumb { background-color: #ffffff; height: 160px; border-radius: 12px; display: flex; justify-content: center; align-items: center; position: relative; border: 1px solid #e2e8f0; margin-bottom: 12px; transition: 0.2s; }
    .doc-mini-thumb:hover { border-color: #3b82f6; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    
    .page-badge { display: none !important; position: absolute; bottom: 8px; right: 8px; background: #f8fafc; padding: 2px 8px; border-radius: 8px; font-size: 12px; font-weight: 700; color: #64748b; border: 1px solid #e2e8f0; }
    
    .doc-mini-title { font-size: 14px; font-weight: 600; color: #3b82f6; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-bottom: 4px;}
    .doc-mini-title:hover { text-decoration: underline; }
    .doc-mini-meta { font-size: 12px; color: #94a3b8; margin-bottom: 8px; }
    .doc-mini-rating { font-size: 12px; font-weight: 700; color: #22c55e; display: flex; align-items: center;}

    .recent-item { text-decoration: none; display: flex; align-items: flex-start; gap: 10px; margin-bottom: 6px; padding: 8px 12px; border-radius: 8px; transition: 0.2s; }
    .recent-item:hover { background-color: #f1f5f9; }
    .recent-item .material-symbols-outlined { color: #93c5fd; font-size: 18px; margin-top: 2px; }
    .recent-item .recent-title { color: #475569; font-size: 14px; font-weight: 500; line-height: 1.4; }
    .recent-item:hover .recent-title { color: #0f172a; }

    /* 🔥 CSS TABS HACK CHO LANDING PAGE 🔥 */
    .tab-input { display: none; }
    .tab-label {
        color: #64748b; font-weight: 500; font-size: 16px; padding-bottom: 12px; cursor: pointer; border-bottom: 3px solid transparent; margin-bottom: -2px; transition: 0.2s;
    }
    .tab-label:hover { color: #0f172a; }
    #tab-uni:checked ~ .tabs-header label[for="tab-uni"],
    #tab-doc:checked ~ .tabs-header label[for="tab-doc"] {
        color: #0f172a; font-weight: 600; border-bottom-color: #3b82f6;
    }
    .tab-content { display: none; text-align: left; }
    #tab-uni:checked ~ #content-uni { display: block; }
    #tab-doc:checked ~ #content-doc { display: block; }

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
# 3. SESSION STATE & PHỤC HỒI URL
# ==========================================
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'username' not in st.session_state: st.session_state.username = ""
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'university' not in st.session_state: st.session_state.university = ""
if 'search_query' not in st.session_state: st.session_state.search_query = ""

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
                
                try:
                    with open(os.path.join(USER_DATA_DIR, f"recent_{user['UserID']}.json"), "r", encoding="utf-8") as f:
                        st.session_state.recent_docs = json.load(f)
                except:
                    st.session_state.recent_docs = []
                
                st.query_params["logged_in"] = "true"
                st.query_params["username"] = user['Username']
                st.query_params["user_id"] = str(user['UserID'])
                if st.session_state.university:
                    st.query_params["university"] = st.session_state.university
                st.rerun()
            else: st.error("Sai tài khoản hoặc mật khẩu!")
            
    with tab2:
        reg_u = st.text_input("Tên đăng nhập:", key="reg_u")
        reg_e = st.text_input("Email:", key="reg_e")
        reg_p = st.text_input("Mật khẩu:", type="password", key="reg_p")
        reg_p2 = st.text_input("Nhập lại mật khẩu:", type="password", key="reg_p2")
        
        if st.button("Đăng ký", type="primary", use_container_width=True):
            if not reg_u or not reg_e or not reg_p:
                st.error("Vui lòng điền đầy đủ thông tin!")
            elif reg_p != reg_p2:
                st.error("Mật khẩu nhập lại không khớp!")
            else:
                success = db.register_user(reg_u, reg_e, reg_p)
                if success:
                    st.success("Đăng ký thành công! Vui lòng chuyển sang tab Đăng nhập.")
                else:
                    st.error("Đăng ký thất bại! Tên đăng nhập hoặc email có thể đã tồn tại.")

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
    
    # 🔥 LOGIC KIỂM TRA ĐIỂM CREDIT KHI DOWNLOAD
    paid_key = f"paid_{doc_id}"
    if paid_key not in st.session_state: 
        st.session_state[paid_key] = False

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Đóng", use_container_width=True, key=f"close_btn_{doc_id}"):
            if "preview_id" in st.query_params:
                del st.query_params["preview_id"]
            st.rerun()
    with col2:
        if file_path and os.path.exists(file_path):
            if not st.session_state.logged_in:
                st.button("Đăng nhập để tải xuống", disabled=True, use_container_width=True, key=f"req_login_btn_{doc_id}")
            else:
                if st.session_state[paid_key]:
                    # Đã thanh toán / Mở khóa
                    with open(file_path, "rb") as f:
                        st.download_button("⬇️ Tải xuống ngay", data=f, file_name=os.path.basename(file_path), type="primary", use_container_width=True, key=f"dl_now_btn_{doc_id}")
                else:
                    # Chưa mở khóa -> Kiểm tra Credits
                    user_credits = db.get_user_credits(st.session_state.user_id)
                    if user_credits > 0:
                        if st.button(f"🔓 Mở khóa tải (-1 Credit) | Dư: {user_credits}", type="primary", use_container_width=True, key=f"unlock_btn_{doc_id}"):
                            if db.deduct_credit(st.session_state.user_id):
                                st.session_state[paid_key] = True
                                st.rerun()
                            else: 
                                st.error("Lỗi: Không thể trừ Credit!")
                    else:
                        st.button("⚠️ Yêu cầu: Upload 1 tài liệu để Tải", disabled=True, use_container_width=True, key=f"no_credit_btn_{doc_id}")
        else:
            st.button("Tải xuống / Chi tiết", type="primary", use_container_width=True, disabled=True, key=f"disabled_dl_btn_{doc_id}")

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
    if os.path.exists("pages/3_Ask_AI.py"): st.page_link("pages/3_Ask_AI.py", label="Ask AI", icon=":material/forum:")
    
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
                    show_preview = False
                    if "preview_id" in st.query_params:
                        del st.query_params["preview_id"]
                    st.session_state.selected_course = c['CourseID']
                    st.switch_page("pages/1_My_Library.py")

        # 🔥 Thêm Nút "Add Courses" ở thanh Sidebar
        st.markdown('<div class="sidebar-add-course-btn"></div>', unsafe_allow_html=True)
        if st.button("+ Add Courses", use_container_width=True, key="add_course_sidebar_btn"):
            show_preview = False
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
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
# 6. GIAO DIỆN CHÍNH
# ==========================================
if not st.session_state.logged_in:
    # ==========================================
    # GIAO DIỆN CHƯA ĐĂNG NHẬP (LANDING PAGE)
    # ==========================================
    st.markdown("""
    <style>
        [data-testid="stMain"] { background-color: #2a0a1f !important; overflow-x: hidden !important; }
        .block-container { padding-top: 1rem !important; max-width: 100% !important; padding-left: 2rem !important; padding-right: 2rem !important;}
        
        /* Hiệu ứng mảng màu (blobs) ở trang chủ */
        .blob-1 { position: fixed; top: 15%; left: 240px; width: 40vw; height: 40vw; background: rgba(219,234,254,0.8); border-radius: 40% 60% 70% 30% / 40% 50% 60% 50%; z-index: 0; transform: translate(-50%, -50%); }
        .blob-2 { position: fixed; bottom: -20%; left: 220px; width: 35vw; height: 35vw; background: rgba(168,85,247,0.8); border-radius: 60% 40% 30% 70% / 50% 40% 60% 50%; z-index: 0; transform: translate(-30%, 0); }
        .blob-3 { position: fixed; top: 30%; right: -5%; width: 25vw; height: 35vw; background: rgba(234,88,12,0.9); border-radius: 30% 70% 50% 50% / 50% 40% 60% 40%; z-index: 0; }
        .blob-4 { position: fixed; bottom: -15%; right: -5%; width: 40vw; height: 40vw; background: rgba(190,242,100,0.9); border-radius: 50% 50% 30% 70% / 40% 60% 40% 60%; z-index: 0; }
        
        div[data-testid="stButton"] button[kind="primary"] { background-color: #22c55e !important; border-color: #22c55e !important; border-radius: 50px !important; padding: 4px 28px !important; font-weight: 700 !important; }
        div[data-testid="stButton"] button[kind="primary"]:hover { background-color: #16a34a !important; border-color: #16a34a !important; }
        
        .white-scroll-section { background-color: #ffffff; margin-left: -2rem; margin-right: -2rem; padding: 80px 2rem 100px 2rem; z-index: 10; margin-top: 120px; position: relative; }
        
        /* HTML Search Box CSS */
        .html-search-container:focus-within { border-color: #3b82f6 !important; box-shadow: 0 0 0 1px #3b82f6 !important; }
        
        /* 💥 CSS HACK ĐỂ SHOW DANH SÁCH UNIVERSITIES BẰNG CHECKBOX 💥 */
        #toggle-unis { display: none; }
        #more-unis { display: none; flex-wrap: wrap; justify-content: center; gap: 14px; width: 100%; }
        #toggle-unis:checked ~ #more-unis { display: flex !important; }
        #toggle-unis:checked ~ .see-all-wrapper { display: none !important; }
        .see-all-label {
            border: 1px solid #e2e8f0; color: #3b82f6; font-weight: 600; padding: 12px 100px; border-radius: 50px; cursor: pointer; background: white; display: inline-block; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: 0.2s;
        }
        .see-all-label:hover { border-color: #cbd5e1; background: #f8fafc; }

        /* 🔥 CSS TABS HACK CHO LANDING PAGE 🔥 */
        .tab-input { display: none; }
        .tab-label {
            color: #64748b; font-weight: 500; font-size: 16px; padding-bottom: 12px; cursor: pointer; border-bottom: 3px solid transparent; margin-bottom: -2px; transition: 0.2s;
        }
        .tab-label:hover { color: #0f172a; }
        #tab-uni:checked ~ .tabs-header label[for="tab-uni"],
        #tab-doc:checked ~ .tabs-header label[for="tab-doc"] {
            color: #0f172a; font-weight: 600; border-bottom-color: #3b82f6;
        }
        .tab-content { display: none; text-align: left; }
        #tab-uni:checked ~ #content-uni { display: block; }
        #tab-doc:checked ~ #content-doc { display: block; }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="blob-1"></div><div class="blob-2"></div><div class="blob-3"></div><div class="blob-4"></div>', unsafe_allow_html=True)
    st.markdown('<div class="content-layer">', unsafe_allow_html=True)
    
    top_c1, top_c2, top_c3 = st.columns([5, 1.8, 1])
    with top_c1:
        st.markdown('<div style="display: flex; gap: 30px; margin-top: 15px;"><a href="#" style="color: white; text-decoration: none; font-weight: 600; font-size: 15px;">University</a><a href="#" style="color: white; text-decoration: none; font-weight: 600; font-size: 15px;">High School</a></div>', unsafe_allow_html=True)
    with top_c2:
        st.markdown('<div style="background: white; color: #0f172a; padding: 8px 16px; border-radius: 50px; display: inline-flex; align-items: center; gap: 8px; font-weight: 600; font-size: 14px; float: right; margin-top: 5px; cursor: pointer;"><span class="material-symbols-outlined" style="color: #ef4444; font-size: 18px;">mic</span> Record class</div>', unsafe_allow_html=True)
    with top_c3:
        if st.button("Sign in", type="primary", use_container_width=True, key="signin_land"):
            show_preview = False
            if "preview_id" in st.query_params: del st.query_params["preview_id"]
            login_dialog()
            
    html_hero = (
        '<div style="text-align: center; color: white; margin-top: 14vh;">'
        '<h1 style="font-size: 52px; font-weight: 800; margin-bottom: 20px; letter-spacing: -1px;">Grow smarter together</h1>'
        '<p style="font-size: 19px; color: #e2e8f0; font-weight: 400; max-width: 550px; margin: 0 auto; line-height: 1.5;">Find top-rated study notes from students taking the same courses as you.</p>'
        '</div>'
        '<div style="background: white; border-radius: 20px; padding: 24px; width: 60%; min-width: 600px; max-width: 800px; margin: 40px auto; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1); position: relative; z-index: 10;">'
        '<div style="display: flex; justify-content: center; gap: 10px; margin-bottom: 20px;">'
        '<div style="background: #ffffff; padding: 8px 20px; border-radius: 50px; font-weight: 600; color: #0f172a; font-size: 15px; border: 1px solid #e2e8f0; box-shadow: 0 2px 4px rgba(0,0,0,0.05); display: flex; align-items: center; gap: 6px; cursor: pointer;">'
        'AI mode <span class="material-symbols-outlined" style="font-size: 18px;">auto_awesome</span>'
        '</div>'
        '<div style="padding: 8px 20px; border-radius: 50px; font-weight: 500; color: #64748b; font-size: 15px; display: flex; align-items: center; gap: 6px; cursor: pointer;">'
        'Search <span class="material-symbols-outlined" style="font-size: 18px;">search</span>'
        '</div>'
        '</div>'
        '<form action="" method="GET" style="margin: 0;">'
        '<div class="html-search-container" style="display: flex; justify-content: space-between; align-items: center; background: #ffffff; padding: 6px 10px 6px 20px; border-radius: 50px; border: 1px solid #e2e8f0; box-shadow: 0 2px 10px rgba(0,0,0,0.02); transition: 0.2s;">'
        '<input type="text" name="search_q" placeholder="Ask a question or Search for study materials..." style="border: none; background: transparent; outline: none; width: 100%; font-size: 16px; color: #0f172a; padding: 6px 0;" required>'
        '<button type="submit" style="background: #f8fafc; border: 1px solid #e2e8f0; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer; transition: 0.2s;" onmouseover="this.style.background=\'#f1f5f9\'" onmouseout="this.style.background=\'#f8fafc\'">'
        '<span class="material-symbols-outlined" style="color: #64748b; font-size: 20px;">arrow_forward</span>'
        '</button>'
        '</div>'
        '</form>'
        '<div style="display: flex; gap: 12px; margin-top: 15px;">'
        '<div style="border: 1px solid #e2e8f0; padding: 8px 16px; border-radius: 50px; font-size: 14px; color: #475569; font-weight: 500; display: flex; align-items: center; gap: 8px; cursor: pointer; background: white;">'
        '<span class="material-symbols-outlined" style="font-size: 18px;">assignment</span> Mock exam'
        '</div>'
        '<div style="border: 1px solid #e2e8f0; padding: 8px 16px; border-radius: 50px; font-size: 14px; color: #475569; font-weight: 500; display: flex; align-items: center; gap: 8px; cursor: pointer; background: white;">'
        '<span class="material-symbols-outlined" style="font-size: 18px;">edit_document</span> Summary'
        '</div>'
        '<div style="border: 1px solid #e2e8f0; padding: 8px 16px; border-radius: 50px; font-size: 14px; color: #475569; font-weight: 500; display: flex; align-items: center; gap: 8px; cursor: pointer; background: white;">'
        '<span class="material-symbols-outlined" style="font-size: 18px;">quiz</span> Quiz'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html_hero, unsafe_allow_html=True)
    
    try: total_users = len(db.get_all_users())
    except: total_users = 0
    try: total_docs = len(db.get_documents_paginated(limit=10000))
    except: total_docs = 0
    try: total_categories = len(db.get_all_categories())
    except: total_categories = 0
    
    # 💥 LOGIC TẠO DANH SÁCH TRƯỜNG ĐỘNG TỪ DATABASE CHUẨN XÁC 💥
    try: uni_list_db = db.get_universities()
    except: uni_list_db = []

    uni_html_visible = ""
    uni_html_hidden = ""
    for i, u in enumerate(uni_list_db):
        u_name = u["UniversityName"]
        safe_uname = urllib.parse.quote(u_name)
        link_html = f'<a href="University?uni={safe_uname}" target="_self" style="text-decoration:none;"><span style="background: white; border: 1px solid #e2e8f0; padding: 12px 24px; border-radius: 50px; color: #475569; font-size: 15px; font-weight: 500; cursor: pointer; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: 0.2s; display:inline-block; margin-bottom:10px;">{u_name}</span></a>'
        if i < 5:
            uni_html_visible += link_html
        else:
            uni_html_hidden += link_html

    hidden_block = f'<div id="more-unis" style="display: none; flex-wrap: wrap; justify-content: center; gap: 14px; width: 100%; margin-top: 14px;">{uni_html_hidden}</div>' if uni_html_hidden else ""
    see_all_btn = f'<div class="see-all-wrapper" style="text-align: center; width: 100%; margin-top: 20px;"><label for="toggle-unis" class="see-all-label">See all</label></div>' if uni_html_hidden else ""
    
    uni_section_html = (
        f'<div style="margin-bottom: 40px;">'
        f'<input type="checkbox" id="toggle-unis" style="display: none;">'
        f'<div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 14px;">'
        f'{uni_html_visible}'
        f'</div>'
        f'{hidden_block}'
        f'{see_all_btn}'
        f'</div>'
    )
    
    # ========================================================
    # 💥 LOGIC TẠO DANH SÁCH TÀI LIỆU LANDING PAGE 
    # ========================================================
    try: landing_docs = db.get_documents_paginated(limit=15)
    except: landing_docs = []

    # Nếu CSDL trống thì dùng bộ fake data giống ảnh để web luôn đẹp
    if not landing_docs:
        landing_docs = [
            {"Title": "Bài Thu Hoạch Học Tập Nghị Quyết Trung Ương...", "CategoryName": "Lịch sử Đảng"},
            {"Title": "36 ĐỀ ÔN THI VÀO 10 MÔN TIẾNG ANH - SỞ...", "CategoryName": "teaching english"},
            {"Title": "BÀI THU HOẠCH Nghị Quyết Đại Hội XIV của...", "CategoryName": "kinh tế chính trị"},
            {"Title": "Giáo trình Kinh tế Chính trị Mác-Lênin - KTCT ch...", "CategoryName": "Kinh tế chính trị Mác"},
            {"Title": "ĐỌC THỬ PHƯƠNG PHÁP ĐẶT CÂU HỎI CỦA...", "CategoryName": "Điều khiển Robot"},
            {"Title": "MỘT SỐ ĐỀ VĂN PHÂN TÍCH TÁC PHẨM TRUYỆN...", "CategoryName": "Lý thuyết tài chính"},
            {"Title": "58 Câu Hỏi Tự Luận Lịch Sử Đảng CSVN – Năm...", "CategoryName": "lịch sử đảng"},
            {"Title": "Giáo trình Tư tưởng Hồ Chí Minh (Lý luận chính t...", "CategoryName": "Tư Tưởng Hồ Chí Minh"},
            {"Title": "Đáp Án 50 Câu Trắc Nghiệm Cuối Khóa...", "CategoryName": "Luật thương mại"},
            {"Title": "Bài Tập Tiếng Trung HSK 1: Dịch Câu và Đọc Hiểu", "CategoryName": "Chinese 1"},
            {"Title": "A Beginner's Guide to the Stock Market: Insights...", "CategoryName": "Mathematics Teaching"},
            {"Title": "TỔNG HỢP BÀI VĂN HAY ĐẠT GIẢI HỌC SINH GIỎI...", "CategoryName": "Lí luận văn học"},
            {"Title": "Giáo Trình TRIẾT HỌC MÁC – Lênin Không...", "CategoryName": "Triết"},
            {"Title": "Câu hỏi trắc nghiệm môn Kinh tế chính trị Mác-...", "CategoryName": "Kinh tế chính trị Mác L..."},
            {"Title": "Tóm tắt Lịch sử Đảng CS Việt Nam – NEU – Đánh...", "CategoryName": "Lịch sử Đảng CSVN"}
        ]

    docs_section_html = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; text-align: left; margin-bottom: 40px;">'
    for idx, d in enumerate(landing_docs):
        title = d.get('Title', 'Untitled')
        cat = d.get('CategoryName', 'General')
        
        docs_section_html += (
            f'<div style="display: flex; gap: 15px; align-items: flex-start; padding: 10px; border-radius: 12px; transition: 0.2s; cursor:pointer;" onmouseover="this.style.background=\'#f8fafc\'" onmouseout="this.style.background=\'transparent\'">'
            f'<div style="min-width: 70px; height: 80px; background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; display: flex; align-items: center; justify-content: center; position: relative;">'
            f'<span class="material-symbols-outlined" style="color: #cbd5e1; font-size: 32px;">description</span>'
            f'</div>'
            f'<div style="flex: 1; overflow: hidden; padding-top: 4px;">'
            f'<div style="color: #3b82f6; font-weight: 500; font-size: 15px; margin-bottom: 6px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; line-height: 1.4;">{title}</div>'
            f'<div style="color: #475569; font-size: 13px; display: flex; align-items: center; gap: 6px;">'
            f'<span class="material-symbols-outlined" style="font-size: 16px;">folder</span> <span style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{cat}</span>'
            f'</div>'
            f'</div>'
            f'</div>'
        )
    docs_section_html += '</div>'
    
    html_scroll_section = (
        f'<div class="white-scroll-section" style="position: relative; overflow: hidden;">'
        f'<div style="position: absolute; left: -2%; top: 15%; width: 400px; height: 500px; z-index: 0; transform: rotate(-15deg);">'
        f'<div style="position: absolute; width: 320px; height: 450px; background: #2a0a1f; border-radius: 40% 30% 40% 30%; left: 40px; top: 0;"></div>'
        f'<div style="position: absolute; width: 260px; height: 380px; background: #fae8ff; border-radius: 30% 20% 30% 25%; left: 60px; top: 30px; display: flex; align-items: center; justify-content: center; flex-direction: column;">'
        f'<span class="material-symbols-outlined" style="font-size: 140px; color: #e879f9; font-weight: 900;">arrow_downward</span>'
        f'<div style="width: 120px; height: 18px; background: #e879f9; border-radius: 10px; margin-top: 10px;"></div>'
        f'</div>'
        f'<div style="position: absolute; width: 300px; height: 250px; background: #e879f9; border-radius: 40% 60% 40% 20%; left: -20px; bottom: -50px;"></div>'
        f'<div style="position: absolute; width: 70px; height: 140px; background: #e879f9; border-radius: 35px; left: 50px; bottom: 130px; transform: rotate(15deg);">'
        f'<div style="position: absolute; top: 10px; right: 5px; width: 20px; height: 35px; background: #2a0a1f; border-radius: 50%;"></div>'
        f'</div>'
        f'</div>'
        f'<div style="position: absolute; right: -50px; top: -50px; width: 250px; height: 150px; background: #d9f99d; border-radius: 50%; z-index: 0; transform: rotate(-20deg);"></div>'
        f'<div style="position: absolute; right: 150px; top: -30px; width: 150px; height: 100px; background: #f472b6; border-radius: 50px; z-index: 0; transform: rotate(15deg);"></div>'
        f'<div style="position: absolute; right: 15%; bottom: 35%; width: 70px; height: 100px; background: #dbeafe; border-radius: 50%; z-index: 0; transform: rotate(30deg);"></div>'
        f'<div style="position: absolute; right: -100px; bottom: -150px; width: 400px; height: 400px; background: #f472b6; border-radius: 40% 60% 30% 70% / 50% 50% 60% 50%; z-index: 0;"></div>'
        f'<div style="max-width: 1000px; margin: 0 auto; position: relative; z-index: 10;">'
        f'<div style="text-align: center; margin-bottom: 100px;">'
        f'<h2 style="font-size: 42px; font-weight: 800; color: #0f172a; margin-bottom: 15px; letter-spacing: -1px;">Cộng đồng học tập đang phát triển</h2>'
        f'<p style="font-size: 18px; color: #475569; margin-bottom: 60px;">Số liệu thực tế từ cộng đồng sinh viên hoạt động sôi nổi của chúng tôi</p>'
        f'<div style="display: flex; justify-content: center; gap: 60px; flex-wrap: wrap;">'
        f'<div style="text-align: center;">'
        f'<div style="font-size: 64px; font-weight: 800; color: #0f172a; line-height: 1;">{total_docs}</div>'
        f'<div style="color: #475569; font-size: 16px; margin: 15px 0; display: flex; align-items: center; justify-content: center; gap: 8px;"><span class="material-symbols-outlined" style="font-size: 20px; color: #94a3b8;">description</span> Tài liệu học tập</div>'
        f'<div style="background-color: #d8b4fe; color: #581c87; font-size: 13px; font-weight: 700; padding: 6px 16px; border-radius: 50px; display: inline-block;">Sẵn sàng sử dụng</div>'
        f'</div>'
        f'<div style="text-align: center;">'
        f'<div style="font-size: 64px; font-weight: 800; color: #0f172a; line-height: 1;">{total_categories}</div>'
        f'<div style="color: #475569; font-size: 16px; margin: 15px 0; display: flex; align-items: center; justify-content: center; gap: 8px;"><span class="material-symbols-outlined" style="font-size: 20px; color: #94a3b8;">account_balance</span> Danh mục/Môn học</div>'
        f'<div style="background-color: #bbf7d0; color: #166534; font-size: 13px; font-weight: 700; padding: 6px 16px; border-radius: 50px; display: inline-block;">Đa dạng chủ đề</div>'
        f'</div>'
        f'<div style="text-align: center;">'
        f'<div style="font-size: 64px; font-weight: 800; color: #0f172a; line-height: 1;">{total_users}</div>'
        f'<div style="color: #475569; font-size: 16px; margin: 15px 0; display: flex; align-items: center; justify-content: center; gap: 8px;"><span class="material-symbols-outlined" style="font-size: 20px; color: #94a3b8;">person</span> Thành viên</div>'
        f'<div style="background-color: #fdba74; color: #9a3412; font-size: 13px; font-weight: 700; padding: 6px 16px; border-radius: 50px; display: inline-block;">Hoạt động tích cực</div>'
        f'</div>'
        f'</div>'
        f'</div>'
        f'<div style="background-color: #f8fafc; border-radius: 32px; padding: 60px 40px; text-align: center;">'
        f'<h2 style="font-size: 38px; font-weight: 800; color: #0f172a; margin-bottom: 15px; letter-spacing: -1px;">Only the best for the best</h2>'
        f'<p style="font-size: 18px; color: #475569; margin-bottom: 50px;">Find the best study documents to ace your way through education.</p>'
        
        f'<input type="radio" name="land-tabs" id="tab-uni" class="tab-input" checked>'
        f'<input type="radio" name="land-tabs" id="tab-doc" class="tab-input">'
        
        f'<div class="tabs-header" style="display: flex; justify-content: center; gap: 40px; margin-bottom: 40px; border-bottom: 1px solid #e2e8f0; padding-bottom: 0;">'
        f'<label for="tab-uni" class="tab-label">Universities</label>'
        f'<label for="tab-doc" class="tab-label">Documents</label>'
        f'</div>'
        
        f'<div id="content-uni" class="tab-content">'
        f'{uni_section_html}'
        f'</div>'
        
        f'<div id="content-doc" class="tab-content">'
        f'{docs_section_html}'
        f'</div>'
        
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(html_scroll_section, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

else:
    # ==========================================
    # GIAO DIỆN ĐÃ ĐĂNG NHẬP (TRANG CHỦ BÌNH THƯỜNG)
    # ==========================================
    st.markdown("""
    <style>
        /* Ép nền trắng chuẩn cho chế độ đã login */
        [data-testid="stMain"] { background-color: #ffffff !important; background-image: none !important; }
        .block-container { padding-top: 1.5rem !important; max-width: 1300px !important; }
        
        /* 🔥 CSS FIX CHO NÚT TRONG BANNER XANH 🔥 */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(#green-banner-anchor) {
            background-color: #f0fdf4 !important;
            border: 1px solid #dcfce7 !important;
            border-radius: 16px !important;
            padding: 20px 24px !important;
            margin-bottom: 40px !important;
        }
        div[data-testid="stVerticalBlock"]:has(#green-banner-anchor) {
            gap: 0 !important;
        }
        #green-banner-anchor ~ div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button {
            background: white !important; border: 1px solid #cbd5e1 !important; border-radius: 50px !important; padding: 6px 16px !important; font-weight: 600 !important; color: #0f172a !important; font-size: 14px !important; box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important; margin-top: 8px !important;
        }
        #green-banner-anchor ~ div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button:hover {
            background: #f8fafc !important;
            border-color: #94a3b8 !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    search_query_in = st.text_input("Search", placeholder="Tìm kiếm tài liệu, môn học...", label_visibility="collapsed", key="search_in")
    
    if search_query_in:
        st.session_state.search_query = search_query_in
        st.switch_page("pages/9_Search.py")
    else:
        st.markdown("<div class='section-title'>Trending in your courses</div>", unsafe_allow_html=True)

        # 🔥 THAY BẰNG CONTAINER CHỨA NÚT STREAMLIT 🔥
        with st.container(border=True):
            st.markdown('<div id="green-banner-anchor"></div>', unsafe_allow_html=True)
            c1, c2 = st.columns([5, 1], vertical_alignment="center")
            with c1:
                st.markdown('<h3 style="color: #166534; margin: 0 0 12px 0; font-size: 16px; font-weight: 600;">Follow courses and get tailored recommendations!</h3>', unsafe_allow_html=True)
                if st.button("Add Courses", icon=":material/add:", key="home_add_courses_btn_main"):
                    show_preview = False
                    if "preview_id" in st.query_params: del st.query_params["preview_id"]
                    add_course_popup()
            with c2:
                st.markdown('<div style="font-size: 60px; color: #22c55e; opacity: 0.8; text-align: right;"><span class="material-symbols-outlined" style="font-size: inherit;">auto_stories</span></div>', unsafe_allow_html=True)

        st.markdown("<div class='section-title'>Top documents for you</div>", unsafe_allow_html=True)

        try: docs = db.get_documents_paginated(limit=10000)
        except: docs = []

        if not docs:
            st.info("Hệ thống chưa có tài liệu nào.")
        else:
            html_cards = "<div style='display: flex; flex-wrap: wrap; gap: 20px; padding-bottom: 50px;'>"
            for idx, d in enumerate(docs):
                doc_id = str(d.get('DocumentID', idx))
                mock_pages = len(d.get('Title', '')) % 30 + 5 
                mock_likes = int((float(d.get('AvgRating', 0)) / 5) * 100) if d.get('AvgRating') else 100
                mock_votes = d.get('RatingCount', 0)
                
                card = f"""
                <a href="?preview_id={doc_id}{base_user_params}" target="_self" style="text-decoration: none; color: inherit; display: block;">
                    <div class="doc-mini-card">
                        <div class="doc-mini-thumb">
                            <span class="material-symbols-outlined" style="font-size: 70px; color: #cbd5e1;">description</span>
                        </div>
                        <div class="doc-mini-title" title="{d.get('Title', '')}">{d.get('Title', 'Untitled')}</div>
                        <div class="doc-mini-meta">{d.get('CategoryName', 'Chung')}</div>
                        <div class="doc-mini-rating">
                            <span class="material-symbols-outlined" style="font-size: 16px; margin-right: 4px;">thumb_up</span> {mock_likes}% <span style="color: #94a3b8; font-weight: 500; margin-left: 4px;">({mock_votes})</span>
                        </div>
                    </div>
                </a>
                """
                html_cards += card.replace('\n', '') 
            html_cards += "</div>"
            st.markdown(html_cards, unsafe_allow_html=True)

# ==========================================
# 7. LOGIC XỬ LÝ KHI CLICK XEM TRƯỚC VÀ LƯU RECENT (JSON)
# ==========================================
if "preview_id" in st.query_params and show_preview:
    p_id = st.query_params["preview_id"]
    
    # Sửa lỗi: Kiểm tra nếu docs tồn tại, nếu không dùng danh sách rỗng
    try: docs = db.get_documents_paginated(limit=10000)
    except: docs = []
    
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
            except Exception as e:
                pass
        
        preview_document_dialog(selected_doc)
    else:
        st.toast("Không tìm thấy thông tin tài liệu!")
        del st.query_params["preview_id"]