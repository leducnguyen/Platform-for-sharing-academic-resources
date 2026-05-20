import mysql.connector
from mysql.connector import pooling, Error
from werkzeug.security import generate_password_hash, check_password_hash
import streamlit as st  

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  
    'database': 'study_docs' 
}

def _ensure_schema(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS DocumentRatings (
            RatingID INT AUTO_INCREMENT PRIMARY KEY,
            DocumentID INT NOT NULL,
            UserID INT NOT NULL,
            Rating TINYINT NOT NULL,
            Comment TEXT NULL,
            CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY uq_doc_user (DocumentID, UserID),
            CONSTRAINT chk_rating_range CHECK (Rating BETWEEN 1 AND 5),
            FOREIGN KEY (DocumentID) REFERENCES Documents(DocumentID) ON DELETE CASCADE,
            FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS DocumentComments (
            CommentID INT AUTO_INCREMENT PRIMARY KEY,
            DocumentID INT NOT NULL,
            UserID INT NOT NULL,
            ParentID INT DEFAULT NULL,
            Content TEXT NOT NULL,
            CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (DocumentID) REFERENCES Documents(DocumentID) ON DELETE CASCADE,
            FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE,
            FOREIGN KEY (ParentID) REFERENCES DocumentComments(CommentID) ON DELETE CASCADE
        )
    """)
    try: cursor.execute("ALTER TABLE Documents ADD COLUMN Downloads INT DEFAULT 0")
    except mysql.connector.Error: pass 
    
    # 🔥 BẢN VÁ: THÊM CỘT CREDITS VÀO BẢNG USERS
    try: cursor.execute("ALTER TABLE Users ADD COLUMN Credits INT DEFAULT 1")
    except mysql.connector.Error: pass 
    
    conn.commit()
    cursor.close()

@st.cache_resource
def init_connection_pool():
    try:
        pool = pooling.MySQLConnectionPool(pool_name="doc_pool", pool_size=10, pool_reset_session=True, **DB_CONFIG)
        conn = pool.get_connection()
        if conn.is_connected():
            _ensure_schema(conn)
            conn.close()
        return pool
    except Error as e:
        print(f"❌ LỖI KHỞI TẠO POOL: {e}")
        return None

db_pool = init_connection_pool()

def get_connection():
    if db_pool:
        try:
            conn = db_pool.get_connection()
            if conn.is_connected(): return conn
        except Error as e: print(f"❌ LỖI KẾT NỐI: {e}")
    return None

# ==========================================
# CÁC HÀM XỬ LÝ CREDITS (ĐIỂM TẢI XUỐNG)
# ==========================================
def get_user_credits(user_id):
    conn = get_connection()
    if not conn: return 0
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Credits FROM Users WHERE UserID = %s", (user_id,))
        res = cursor.fetchone()
        return res['Credits'] if res else 0
    except: return 0
    finally:
        if conn and conn.is_connected(): conn.close()

def add_credit(user_id, amount=1):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE Users SET Credits = Credits + %s WHERE UserID = %s", (amount, user_id))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def deduct_credit(user_id, amount=1):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Credits FROM Users WHERE UserID = %s", (user_id,))
        res = cursor.fetchone()
        if res and res['Credits'] >= amount:
            cursor.execute("UPDATE Users SET Credits = Credits - %s WHERE UserID = %s", (amount, user_id))
            conn.commit()
            return True
        return False
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

# --- USERS ---
def get_all_users():
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT UserID, Username, Email FROM Users")
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()
        
def login_user(username, password):
    conn = get_connection()
    if not conn: return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT UserID, Username, PasswordHash FROM Users WHERE Username = %s", (username,))
        user = cursor.fetchone()
        if user and check_password_hash(user['PasswordHash'], password):
            return {'UserID': user['UserID'], 'Username': user['Username']}
        return None
    finally:
        if conn and conn.is_connected(): conn.close()

def register_user(username, email, password):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        hashed_pw = generate_password_hash(password)
        cursor.execute("INSERT INTO Users (Username, Email, PasswordHash) VALUES (%s, %s, %s)", (username, email, hashed_pw))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def update_password(email, new_password):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        hashed_pw = generate_password_hash(new_password)
        cursor.execute("UPDATE Users SET PasswordHash = %s WHERE Email = %s", (hashed_pw, email))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

@st.cache_data(ttl=2, show_spinner=False)
def get_user_stats(username):
    conn = get_connection()
    if not conn: return {"uploads": 0, "upvotes": 0}
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as count FROM Documents d JOIN Users u ON d.UserID = u.UserID WHERE u.Username = %s", (username,))
        uploads = cursor.fetchone()['count']
        query = "SELECT SUM(r.Rating) as total_stars FROM DocumentRatings r JOIN Documents d ON r.DocumentID = d.DocumentID JOIN Users u ON d.UserID = u.UserID WHERE u.Username = %s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()
        upvotes = int(result['total_stars']) if result['total_stars'] else 0
        return {"uploads": uploads, "upvotes": upvotes}
    finally:
        if conn and conn.is_connected(): conn.close()

@st.cache_data(ttl=2, show_spinner=False)
def get_documents_paginated(limit=6, offset=0, search_q="", category_name="Tất cả các môn"):
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name AS CategoryName, u.Username AS Owner, COALESCE(AVG(r.Rating), 0) AS AvgRating, COUNT(r.RatingID) AS RatingCount FROM Documents d LEFT JOIN Categories c ON d.CategoryID = c.CategoryID LEFT JOIN Users u ON d.UserID = u.UserID LEFT JOIN DocumentRatings r ON d.DocumentID = r.DocumentID WHERE 1=1"
        params = []
        if search_q:
            query += " AND d.Title LIKE %s"
            params.append(f"%{search_q}%")
        if category_name and category_name not in ["Tất cả các môn", "Tất cả môn học"]:
            query += " AND c.Name = %s"
            params.append(category_name)
        query += " GROUP BY d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name, u.Username ORDER BY d.UploadDate DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        cursor.execute(query, tuple(params))
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()

@st.cache_data(ttl=2, show_spinner=False)
def get_user_documents(user_id):
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name AS CategoryName, u.Username AS Owner, COALESCE(AVG(r.Rating), 0) AS AvgRating, COUNT(r.RatingID) AS RatingCount FROM Documents d LEFT JOIN Categories c ON d.CategoryID = c.CategoryID LEFT JOIN Users u ON d.UserID = u.UserID LEFT JOIN DocumentRatings r ON d.DocumentID = r.DocumentID WHERE d.UserID = %s GROUP BY d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name, u.Username ORDER BY d.UploadDate DESC"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()

@st.cache_data(ttl=2, show_spinner=False)
def get_top_rated_documents(limit=5):
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name AS CategoryName, u.Username AS Owner, COALESCE(AVG(r.Rating), 0) AS AvgRating, COUNT(r.RatingID) AS RatingCount FROM Documents d LEFT JOIN Categories c ON d.CategoryID = c.CategoryID LEFT JOIN Users u ON d.UserID = u.UserID LEFT JOIN DocumentRatings r ON d.DocumentID = r.DocumentID GROUP BY d.DocumentID, d.Title, d.FileName, d.FilePath, d.UploadDate, d.Downloads, c.Name, u.Username ORDER BY (COALESCE(AVG(r.Rating), 0) * 2 + d.Downloads) DESC, d.UploadDate DESC LIMIT %s"
        cursor.execute(query, (limit,))
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()

@st.cache_data(ttl=3600, show_spinner=False)
def get_all_categories():
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Categories")
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()

def add_category(name):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Categories (Name) VALUES (%s)", (name,))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def add_document(title, filename, filepath, user_id, category_id, course_id=None):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        query = "INSERT INTO Documents (Title, FileName, FilePath, UserID, CategoryID, CourseID) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (title, filename, filepath, user_id, category_id, course_id))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def increment_download(document_id):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE Documents SET Downloads = Downloads + 1 WHERE DocumentID = %s", (document_id,))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def get_user_document_rating(document_id, user_id):
    conn = get_connection()
    if not conn: return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Rating, Comment FROM DocumentRatings WHERE DocumentID = %s AND UserID = %s", (document_id, user_id))
        return cursor.fetchone()
    finally:
        if conn and conn.is_connected(): conn.close()

def upsert_document_rating(document_id, user_id, rating, comment):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        query = "INSERT INTO DocumentRatings (DocumentID, UserID, Rating, Comment) VALUES (%s, %s, %s, %s) ON DUPLICATE KEY UPDATE Rating = VALUES(Rating), Comment = VALUES(Comment), UpdatedAt = CURRENT_TIMESTAMP"
        cursor.execute(query, (document_id, user_id, rating, comment if comment else None))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def get_user_courses(user_id):
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT c.* FROM Courses c JOIN User_Courses uc ON c.CourseID = uc.CourseID WHERE uc.UserID = %s"
        cursor.execute(query, (user_id,))
        return cursor.fetchall()
    finally:
        if conn and conn.is_connected(): conn.close()

def add_new_course_to_user(user_id, course_code, course_name):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT IGNORE INTO Courses (CourseCode, CourseName) VALUES (%s, %s)", (course_code, course_name))
        cursor.execute("SELECT CourseID FROM Courses WHERE CourseCode = %s", (course_code,))
        result = cursor.fetchone()
        if not result: return False
        course_id = result[0]
        cursor.execute("INSERT IGNORE INTO User_Courses (UserID, CourseID) VALUES (%s, %s)", (user_id, course_id))
        conn.commit()
        return True
    except Exception as e: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def get_docs_by_course(course_id):
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Documents WHERE CourseID = %s ORDER BY DocumentID DESC", (course_id,))
        return cursor.fetchall()
    except: return []
    finally:
        if conn and conn.is_connected(): conn.close()

def get_universities():
    conn = get_connection()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Universities ORDER BY UniversityName")
        return cursor.fetchall()
    except: return []
    finally:
        if conn and conn.is_connected(): conn.close()

def add_university(university_name):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Universities (UniversityName) VALUES (%s)", (university_name,))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()

def update_user_university(user_id, university_id):
    conn = get_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE Users SET UniversityID = %s WHERE UserID = %s", (university_id, user_id))
        conn.commit()
        return True
    except: return False
    finally:
        if conn and conn.is_connected(): conn.close()