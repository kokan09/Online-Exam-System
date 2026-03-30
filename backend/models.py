import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from backend.config import Config
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@contextmanager
def get_db_connection():
    conn = None
    try:
        conn = mysql.connector.connect(**Config.get_db_config())
        yield conn
    except Error as e:
        print(f"DB error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn and conn.is_connected():
            conn.close()

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                role ENUM('admin','student') NOT NULL DEFAULT 'student',
                email VARCHAR(150),
                full_name VARCHAR(150)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_name VARCHAR(200) NOT NULL,
                duration INT NOT NULL DEFAULT 10,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active TINYINT(1) DEFAULT 1
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_id INT NOT NULL,
                question TEXT NOT NULL,
                option1 VARCHAR(300) NOT NULL,
                option2 VARCHAR(300) NOT NULL,
                option3 VARCHAR(300) NOT NULL,
                option4 VARCHAR(300) NOT NULL,
                correct_answer TINYINT NOT NULL,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                exam_id INT NOT NULL,
                score INT NOT NULL DEFAULT 0,
                total INT NOT NULL DEFAULT 0,
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (exam_id) REFERENCES exams(id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                exam_id INT NOT NULL,
                status ENUM('present', 'absent') NOT NULL DEFAULT 'present',
                marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(id),
                FOREIGN KEY (exam_id) REFERENCES exams(id),
                UNIQUE KEY unique_student_exam (student_id, exam_id)
            )
        """)
        # Default admin
        admin_hash = '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9'  # admin123
        cursor.execute("SELECT id FROM users WHERE username='admin'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES (%s,%s,'admin','Administrator')",
                ('admin', admin_hash)
            )
        conn.commit()
        cursor.close()

# Auth
def authenticate_user(username, password):
    with get_db_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, hash_password(password)))
        user = cursor.fetchone()
        cursor.close()
        return user

# Admin dashboard stats
def get_admin_stats():
    with get_db_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS cnt FROM users WHERE role='student'")
        student_count = cursor.fetchone()['cnt']
        cursor.execute("SELECT COUNT(*) AS cnt FROM exams")
        exam_count = cursor.fetchone()['cnt']
        cursor.execute("SELECT COUNT(*) AS cnt FROM results")
        result_count = cursor.fetchone()['cnt']
        cursor.execute("""
            SELECT r.*, u.full_name, e.exam_name
            FROM results r JOIN users u ON r.student_id=u.id
            JOIN exams e ON r.exam_id=e.id ORDER BY r.attempted_at DESC LIMIT 10
        """)
        recent_results = cursor.fetchall()
        cursor.close()
        return {
            'student_count': student_count,
            'exam_count': exam_count,
            'result_count': result_count,
            'recent_results': recent_results
        }

# More model functions will be added (exams, questions, etc.)
