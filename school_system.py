# school_system.py
from customtkinter import CTkScrollableFrame
import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import platform
from datetime import datetime
import random
import os

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
DB_FILE = "school_system.db"
DATA_DIR = "school_data"

# Create data directory if it doesn't exist
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DB_PATH = os.path.join(DATA_DIR, DB_FILE)

# Note: Font definitions are moved inside classes to avoid early initialization

# Modern color palette
BG_COLOR = "#0F0F0F"
SURFACE_COLOR = "#1A1A1A"
PRIMARY = ("#2196F3", "#1976D2")
SECONDARY = ("#4CAF50", "#388E3C")
ACCENT = ("#FF9800", "#F57C00")
HOVER = ("#42A5F5", "#1E88E5")
ERROR = ("#F44336", "#D32F2F")

# ------------------------------------------------------------------
# Database Functions
# ------------------------------------------------------------------
def calculate_age(birthdate):
    """Calculate age from birthdate string (YYYY-MM-DD)"""
    try:
        birth_date = datetime.strptime(birthdate, "%Y-%m-%d")
        today = datetime.now()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    except:
        return None

def generate_student_id():
    """Generate a unique student ID"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_num = random.randint(100, 999)
    return f"STU-{timestamp}-{random_num}"

def create_tables():
    """Create database tables if they don't exist"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Students table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            middle_name TEXT,
            gender TEXT NOT NULL,
            birthdate TEXT NOT NULL,
            age INTEGER NOT NULL,
            grade_level TEXT NOT NULL,
            strand TEXT NOT NULL,
            section TEXT NOT NULL,
            lrn TEXT,
            guardian_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            address TEXT NOT NULL,
            enrollment_date TEXT DEFAULT CURRENT_DATE
        )
    ''')
    
    # Medical records table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS medical_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            blood_type TEXT,
            allergies TEXT,
            medical_conditions TEXT,
            medications TEXT,
            emergency_contact TEXT,
            emergency_phone TEXT,
            last_checkup TEXT,
            notes TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')
    
    # Staff accounts table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS staff (
            staff_id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            position TEXT NOT NULL,
            access_level INTEGER DEFAULT 1
        )
    ''')
    
    # Check if default admin exists
    cur.execute("SELECT COUNT(*) FROM staff WHERE username = 'admin'")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO staff (staff_id, username, password_hash, full_name, position, access_level) VALUES (?, ?, ?, ?, ?, ?)",
            ("ADMIN001", "admin", "admin123", "System Administrator", "Administrator", 3)
        )
        print("✅ Created default admin account: admin / admin123")
    
    # Add sample students if none exist
    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        add_sample_students(cur)
        print("✅ Added sample student data")
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")

def add_sample_students(cur):
    """Add sample student data for testing"""
    sample_students = [
        ("Juan", "Dela", "Cruz", "2005-03-15", "Male", "11", "ABM", "A", "123456789012", "Maria Dela Cruz", "09123456789", "123 Main St, Manila"),
        ("Maria", "Santos", "Reyes", "2005-07-22", "Female", "11", "HUMMS", "B", "234567890123", "Pedro Santos", "09234567890", "456 Elm St, Quezon City"),
        ("Pedro", "Gonzales", "Lim", "2004-11-05", "Male", "12", "ICT", "A", "345678901234", "Sofia Gonzales", "09345678901", "789 Oak St, Makati"),
        ("Ana", "Reyes", "Tan", "2004-09-18", "Female", "12", "HE", "C", "456789012345", "Carlos Reyes", "09456789012", "321 Pine St, Taguig"),
        ("Luis", "Torres", "Sy", "2005-01-30", "Male", "11", "ICT", "D", "567890123456", "Elena Torres", "09567890123", "654 Maple St, Pasig"),
        ("Sofia", "Lim", "Chua", "2005-05-12", "Female", "11", "ABM", "A", "678901234567", "Miguel Lim", "09678901234", "987 Cedar St, Mandaluyong"),
        ("Carlos", "Tan", "Ong", "2004-12-08", "Male", "12", "HUMMS", "B", "789012345678", "Rosa Tan", "09789012345", "147 Birch St, Paranaque"),
        ("Elena", "Chua", "Go", "2004-08-25", "Female", "12", "HE", "C", "890123456789", "Luis Chua", "09890123456", "258 Walnut St, Las Pinas")
    ]
    
    for i, student in enumerate(sample_students):
        student_id = f"STU-202400{100 + i}"
        age = calculate_age(student[3])
        
        cur.execute('''
            INSERT INTO students (student_id, first_name, last_name, middle_name, birthdate, gender, 
                                age, grade_level, strand, section, lrn, guardian_name, contact_number, address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (student_id, student[0], student[1], student[2], student[3], student[4], age, 
              student[5], student[6], student[7], student[8], student[9], student[10], student[11]))
        
        # Add sample medical records for some students
        if i % 2 == 0:
            cur.execute('''
                INSERT INTO medical_records (student_id, blood_type, allergies, medical_conditions, 
                                           emergency_contact, emergency_phone)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, "O+", "Peanuts", "Asthma", student[9], student[10]))

# ------------------------------------------------------------------
# Helper Functions for Font Creation
# ------------------------------------------------------------------
def get_global_font():
    """Helper function to create font after root exists"""
    return ctk.CTkFont(family="Segoe UI", size=13)

def get_title_font():
    """Helper function to create title font after root exists"""
    return ctk.CTkFont(family="Segoe UI", size=17, weight="bold")

def get_header_font():
    """Helper function to create header font after root exists"""
    return ctk.CTkFont(family="Segoe UI", size=20, weight="bold")

# ------------------------------------------------------------------
# Authentication Window
# ------------------------------------------------------------------
class LoginWindow(ctk.CTkToplevel):
    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.title("🔐 Staff Login - FEPC School System")
        self.geometry("400x350")
        self.resizable(False, False)
        self.configure(fg_color=BG_COLOR)
        self.on_success = on_success
        self.create_widgets()
        self.grab_set()
        
        # Center the window
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_widgets(self):
        # Create fonts
        title_font = ctk.CTkFont(family="Segoe UI", size=24, weight="bold")
        global_font = get_global_font()
        
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(pady=30)
        
        ctk.CTkLabel(
            header_frame,
            text="🏫 FEPC School System",
            font=title_font
        ).pack()
        
        ctk.CTkLabel(
            header_frame,
            text="Staff Login",
            font=global_font,
            text_color="#AAAAAA"
        ).pack(pady=5)
        
        # Login form
        form_frame = ctk.CTkFrame(self, fg_color=SURFACE_COLOR, corner_radius=12)
        form_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # Username
        ctk.CTkLabel(
            form_frame,
            text="Username:",
            font=global_font
        ).pack(pady=(20, 5), padx=20, anchor="w")
        
        self.username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter username",
            font=global_font,
            height=40,
            corner_radius=8
        )
        self.username_entry.pack(pady=(0, 15), padx=20, fill="x")
        self.username_entry.insert(0, "admin")  # Default username
        
        # Password
        ctk.CTkLabel(
            form_frame,
            text="Password:",
            font=global_font
        ).pack(pady=(0, 5), padx=20, anchor="w")
        
        self.password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter password",
            font=global_font,
            height=40,
            corner_radius=8,
            show="•"
        )
        self.password_entry.pack(pady=(0, 25), padx=20, fill="x")
        self.password_entry.insert(0, "admin123")  # Default password
        
        # Login button
        login_btn = ctk.CTkButton(
            form_frame,
            text="Login",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=PRIMARY,
            hover_color=HOVER,
            command=self.authenticate
        )
        login_btn.pack(pady=(0, 20), padx=20, fill="x")
        
        # Bind Enter key
        self.password_entry.bind("<Return>", lambda e: self.authenticate())
        self.username_entry.focus_set()
        
    def authenticate(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
            
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT * FROM staff WHERE username = ?", (username,))
        staff = cur.fetchone()
        conn.close()
        
        if staff:
            # Simple password check (in production, use proper hashing)
            stored_password = staff[2]  # password_hash field
            if password == stored_password:
                self.destroy()
                self.on_success(staff[3])  # Pass staff name
                return
                
        messagebox.showerror("Login Failed", "Invalid username or password")

# ------------------------------------------------------------------
# Dashboard Page
# ------------------------------------------------------------------
class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, staff_name):
        super().__init__(parent, fg_color=BG_COLOR)
        self.staff_name = staff_name
        self.create_widgets()
        
    def create_widgets(self):
        # Create fonts
        global_font = get_global_font()
        title_font = ctk.CTkFont(family="Segoe UI", size=28, weight="bold")
        header_font = get_header_font()
        
        # Welcome header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(pady=(30, 20), padx=30, fill="x")
        
        ctk.CTkLabel(
            header_frame,
            text=f"👋 Welcome, {self.staff_name}!",
            font=title_font
        ).pack(side="left")
        
        # Current time
        current_time = datetime.now().strftime("%B %d, %Y %I:%M %p")
        ctk.CTkLabel(
            header_frame,
            text=current_time,
            font=global_font,
            text_color="#AAAAAA"
        ).pack(side="right")
        
        # Stats cards
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(pady=20, padx=30, fill="x")
        
        stats_data = [
            ("Total Students", "👥", "#4CAF50", self.get_total_students()),
            ("Grade 11", "11️⃣", "#2196F3", self.get_students_by_grade("11")),
            ("Grade 12", "12️⃣", "#FF9800", self.get_students_by_grade("12")),
            ("New This Month", "📅", "#9C27B0", self.get_new_this_month())
        ]
        
        for i, (title, icon, color, value) in enumerate(stats_data):
            card = self.create_stat_card(stats_frame, title, icon, color, value, global_font)
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Strand statistics
        strand_frame = ctk.CTkFrame(self, fg_color=SURFACE_COLOR, corner_radius=16)
        strand_frame.pack(pady=20, padx=30, fill="x")
        
        ctk.CTkLabel(
            strand_frame,
            text="📊 Strand Distribution",
            font=header_font
        ).pack(pady=(20, 15), padx=20, anchor="w")
        
        strands = ["ABM", "HE", "HUMMS", "ICT"]
        strand_colors = ["#2196F3", "#4CAF50", "#FF9800", "#9C27B0"]
        
        strand_stats = ctk.CTkFrame(strand_frame, fg_color="transparent")
        strand_stats.pack(padx=20, pady=(0, 20), fill="x")
        
        for i, strand in enumerate(strands):
            count = self.get_students_by_strand(strand)
            stat_frame = ctk.CTkFrame(strand_stats, fg_color="transparent")
            stat_frame.grid(row=0, column=i, padx=10, sticky="nsew")
            strand_stats.grid_columnconfigure(i, weight=1)
            
            ctk.CTkLabel(
                stat_frame,
                text=strand,
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=strand_colors[i]
            ).pack()
            
            ctk.CTkLabel(
                stat_frame,
                text=str(count),
                font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold")
            ).pack(pady=5)
        
        # Quick actions
        actions_frame = ctk.CTkFrame(self, fg_color=SURFACE_COLOR, corner_radius=16)
        actions_frame.pack(pady=20, padx=30, fill="both", expand=True)
        
        ctk.CTkLabel(
            actions_frame,
            text="🚀 Quick Actions",
            font=header_font
        ).pack(pady=(20, 10), padx=20, anchor="w")
        
        actions = [
            ("➕ Add New Student", "Register a new student", PRIMARY, lambda: show_page("StudentManagerPage")),
            ("📋 View All Students", "Browse student database", SECONDARY, lambda: show_page("StudentListPage")),
            ("🏥 Medical Records", "Access medical information", ("#E91E63", "#C2185B"), lambda: show_page("MedicalPage")),
            ("📈 Generate Report", "Create student reports", ACCENT, self.generate_report)
        ]
        
        for text, desc, color, command in actions:
            btn = ctk.CTkButton(
                actions_frame,
                text=text,
                font=ctk.CTkFont(family="Segoe UI", size=14),
                height=50,
                corner_radius=10,
                fg_color=color,
                hover_color=color[1] if isinstance(color, tuple) else color,
                anchor="w",
                command=command
            )
            btn.pack(pady=5, padx=20, fill="x")
            
            ctk.CTkLabel(
                actions_frame,
                text=desc,
                font=global_font,
                text_color="#AAAAAA"
            ).pack(pady=(0, 10), padx=40, anchor="w")
    
    def create_stat_card(self, parent, title, icon, color, value, font):
        card = ctk.CTkFrame(parent, fg_color=SURFACE_COLOR, corner_radius=12)
        
        icon_frame = ctk.CTkFrame(card, fg_color=color, corner_radius=8, width=50, height=50)
        icon_frame.pack(side="left", padx=15, pady=15)
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text=icon,
            font=ctk.CTkFont(size=24)
        ).pack(expand=True)
        
        text_frame = ctk.CTkFrame(card, fg_color="transparent")
        text_frame.pack(side="left", padx=(0, 15), pady=15, fill="both", expand=True)
        
        ctk.CTkLabel(
            text_frame,
            text=title,
            font=font,
            text_color="#AAAAAA"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            text_frame,
            text=str(value),
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold")
        ).pack(anchor="w", pady=(5, 0))
        
        return card
    
    def get_total_students(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students")
        count = cur.fetchone()[0] or 0
        conn.close()
        return count
    
    def get_students_by_grade(self, grade):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students WHERE grade_level = ?", (grade,))
        count = cur.fetchone()[0] or 0
        conn.close()
        return count
    
    def get_students_by_strand(self, strand):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students WHERE strand = ?", (strand,))
        count = cur.fetchone()[0] or 0
        conn.close()
        return count
    
    def get_new_this_month(self):
        current_month = datetime.now().strftime("%Y-%m")
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM students WHERE strftime('%Y-%m', enrollment_date) = ?", (current_month,))
        count = cur.fetchone()[0] or 0
        conn.close()
        return count
    
    def generate_report(self):
        messagebox.showinfo("Report Generated", "Student report has been generated and saved to 'school_data/report.txt'")
        
        # Create a simple report file
        report_content = f"""FEPC School System - Student Report
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Generated by: {self.staff_name}

Total Students: {self.get_total_students()}
Grade 11 Students: {self.get_students_by_grade("11")}
Grade 12 Students: {self.get_students_by_grade("12")}

Strand Distribution:
- ABM: {self.get_students_by_strand("ABM")} students
- HE: {self.get_students_by_strand("HE")} students
- HUMMS: {self.get_students_by_strand("HUMMS")} students
- ICT: {self.get_students_by_strand("ICT")} students

New Students This Month: {self.get_new_this_month()}
"""
        
        report_path = os.path.join(DATA_DIR, "report.txt")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)

# ------------------------------------------------------------------
# Student List Page
# ------------------------------------------------------------------
class StudentListPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG_COLOR)
        self.current_filter = "All"
        self.search_query = ""
        self.create_widgets()
        self.load_students()
        
    def create_widgets(self):
        # Create fonts
        global_font = get_global_font()
        header_font = get_header_font()
        
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(pady=20, padx=30, fill="x")
        
        ctk.CTkLabel(
            header_frame,
            text="📋 Student Directory",
            font=header_font
        ).pack(side="left")
        
        # Back button
        ctk.CTkButton(
            header_frame,
            text="← Dashboard",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("DashboardPage")
        ).pack(side="right")
        
        # Search and filter
        control_frame = ctk.CTkFrame(self, fg_color="transparent")
        control_frame.pack(pady=(0, 20), padx=30, fill="x")
        
        # Search bar
        search_frame = ctk.CTkFrame(control_frame, fg_color=SURFACE_COLOR, corner_radius=10)
        search_frame.pack(side="left", fill="x", expand=True)
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search by name, LRN, or section...",
            font=global_font,
            height=40,
            border_width=0,
            fg_color="transparent"
        )
        self.search_entry.pack(side="left", padx=15, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        ctk.CTkButton(
            search_frame,
            text="🔍",
            width=40,
            height=40,
            corner_radius=10,
            fg_color=PRIMARY,
            hover_color=HOVER,
            command=self.on_search
        ).pack(side="right", padx=5)
        
        # Filter buttons
        filter_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        filter_frame.pack(side="right", padx=(20, 0))
        
        filters = ["All", "Grade 11", "Grade 12"]
        for i, filter_text in enumerate(filters):
            btn = ctk.CTkButton(
                filter_frame,
                text=filter_text,
                font=global_font,
                width=100,
                height=35,
                corner_radius=8,
                fg_color=PRIMARY if filter_text == "All" else SURFACE_COLOR,
                hover_color=HOVER if filter_text == "All" else "#2A2A2A",
                command=lambda f=filter_text: self.apply_filter(f)
            )
            btn.grid(row=0, column=i, padx=5)
        
        # Add student button
        ctk.CTkButton(
            control_frame,
            text="➕ Add Student",
            width=120,
            height=40,
            corner_radius=10,
            fg_color=SECONDARY,
            hover_color=SECONDARY[1],
            font=global_font,
            command=lambda: show_page("StudentManagerPage")
        ).pack(side="right", padx=(10, 0))
        
        # Student list container
        self.list_container = CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=PRIMARY[1],
            scrollbar_button_hover_color=HOVER[1]
        )
        self.list_container.pack(pady=(0, 20), padx=30, fill="both", expand=True)
        self.list_container._scrollbar.configure(width=10)
        
    def create_student_card(self, student_data):
        student_id, last_name, first_name, grade, strand, section, lrn = student_data
        
        card = ctk.CTkFrame(
            self.list_container,
            fg_color=SURFACE_COLOR,
            corner_radius=12,
            border_width=1,
            border_color="#2A2A2A"
        )
        card.pack(pady=5, fill="x")
        
        # Student info
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", padx=20, pady=15, fill="both", expand=True)
        
        # Name and ID
        name_label = ctk.CTkLabel(
            info_frame,
            text=f"{last_name}, {first_name}",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold")
        )
        name_label.pack(anchor="w")
        
        details_label = ctk.CTkLabel(
            info_frame,
            text=f"ID: {student_id} | LRN: {lrn or 'N/A'}",
            font=get_global_font(),
            text_color="#AAAAAA"
        )
        details_label.pack(anchor="w", pady=(2, 0))
        
        # Grade and section
        grade_color = "#2196F3" if grade == "11" else "#FF9800"
        class_label = ctk.CTkLabel(
            info_frame,
            text=f"Grade {grade} • {strand} • Section {section}",
            font=get_global_font(),
            text_color=grade_color
        )
        class_label.pack(anchor="w", pady=(5, 0))
        
        # Action buttons
        action_frame = ctk.CTkFrame(card, fg_color="transparent")
        action_frame.pack(side="right", padx=15, pady=15)
        
        ctk.CTkButton(
            action_frame,
            text="View/Edit",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=get_global_font(),
            command=lambda sid=student_id: show_page("StudentManagerPage", sid)
        ).pack(pady=2)
        
        ctk.CTkButton(
            action_frame,
            text="Medical",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=SECONDARY,
            hover_color=SECONDARY[1],
            font=get_global_font(),
            command=lambda sid=student_id: show_page("MedicalPage", sid)
        ).pack(pady=2)
        
        ctk.CTkButton(
            action_frame,
            text="Delete",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=ERROR,
            hover_color=ERROR[1],
            font=get_global_font(),
            command=lambda sid=student_id: self.delete_student(sid)
        ).pack(pady=2)
    
    def load_students(self, filter_grade=None, search=None):
        # Clear existing cards
        for widget in self.list_container.winfo_children():
            widget.destroy()
        
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        query = """
            SELECT student_id, last_name, first_name, grade_level, strand, section, lrn 
            FROM students 
            WHERE 1=1
        """
        params = []
        
        if filter_grade and filter_grade != "All":
            if filter_grade == "Grade 11":
                query += " AND grade_level = ?"
                params.append("11")
            elif filter_grade == "Grade 12":
                query += " AND grade_level = ?"
                params.append("12")
        
        if search:
            query += " AND (last_name LIKE ? OR first_name LIKE ? OR lrn LIKE ? OR section LIKE ?)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term, search_term, search_term])
        
        query += " ORDER BY last_name, first_name"
        cur.execute(query, params)
        students = cur.fetchall()
        conn.close()
        
        if not students:
            empty_label = ctk.CTkLabel(
                self.list_container,
                text="📭 No students found",
                font=ctk.CTkFont(family="Segoe UI", size=16),
                text_color="#888888"
            )
            empty_label.pack(pady=50)
        else:
            for student in students:
                self.create_student_card(student)
    
    def on_search(self, event=None):
        self.search_query = self.search_entry.get().strip()
        self.load_students(self.current_filter, self.search_query)
    
    def apply_filter(self, filter_text):
        self.current_filter = filter_text
        self.load_students(filter_text, self.search_query)
        
        # Update button colors
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkFrame):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkButton) and child.cget("text") in ["All", "Grade 11", "Grade 12"]:
                        child.configure(fg_color=PRIMARY if child.cget("text") == filter_text else SURFACE_COLOR)
    
    def delete_student(self, student_id):
        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this student? This action cannot be undone."):
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                
                # Delete medical records first (foreign key constraint)
                cur.execute("DELETE FROM medical_records WHERE student_id = ?", (student_id,))
                
                # Delete student
                cur.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Success", "Student deleted successfully!")
                self.load_students(self.current_filter, self.search_query)
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete student: {str(e)}")

# ------------------------------------------------------------------
# Student Manager Page
# ------------------------------------------------------------------
class StudentManagerPage(ctk.CTkFrame):
    def __init__(self, parent, edit_student_id=None):
        super().__init__(parent, fg_color=BG_COLOR)
        self.edit_student_id = edit_student_id
        self.create_widgets()
        if edit_student_id:
            self.load_student_data()
        else:
            self.clear_form()
    
    def create_widgets(self):
        # Scrollable container
        self.scroll_container = CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.pack(fill="both", expand=True, padx=20, pady=20)
        self.scroll_container._scrollbar.configure(width=10)
        
        # Create fonts
        global_font = get_global_font()
        header_font = get_header_font()
        section_font = ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        
        # Header
        header_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        header_frame.pack(pady=(0, 20), fill="x")
        
        title_text = "✏️ Edit Student" if self.edit_student_id else "➕ Add New Student"
        ctk.CTkLabel(
            header_frame,
            text=title_text,
            font=header_font
        ).pack(side="left")
        
        # Back button
        ctk.CTkButton(
            header_frame,
            text="← Back to List",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("StudentListPage")
        ).pack(side="right")
        
        # Main form container
        form_container = ctk.CTkFrame(
            self.scroll_container,
            fg_color=SURFACE_COLOR,
            corner_radius=16
        )
        form_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Personal Information Section
        personal_frame = self.create_section(form_container, "👤 Personal Information", section_font)
        
        # Two-column layout for personal info
        personal_cols = ctk.CTkFrame(personal_frame, fg_color="transparent")
        personal_cols.pack(fill="x", padx=20, pady=10)
        
        # Left column
        left_col = ctk.CTkFrame(personal_cols, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.last_name_entry = self.create_form_field(left_col, "Last Name:*", global_font)
        self.first_name_entry = self.create_form_field(left_col, "First Name:*", global_font)
        self.middle_name_entry = self.create_form_field(left_col, "Middle Name:", global_font)
        self.lrn_entry = self.create_form_field(left_col, "LRN (Optional):", global_font)
        
        # Right column
        right_col = ctk.CTkFrame(personal_cols, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.birthdate_entry = self.create_form_field(right_col, "Birthdate (YYYY-MM-DD):*", global_font, "2005-03-15")
        self.gender_combo = self.create_combo_field(right_col, "Gender:*", ["Male", "Female"], global_font)
        self.guardian_entry = self.create_form_field(right_col, "Guardian's Name:*", global_font)
        self.contact_entry = self.create_form_field(right_col, "Contact Number:*", global_font, "09123456789")
        
        # Academic Information Section
        academic_frame = self.create_section(form_container, "📚 Academic Information", section_font)
        
        # Grade level selection
        grade_frame = ctk.CTkFrame(academic_frame, fg_color="transparent")
        grade_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            grade_frame,
            text="Grade Level:*",
            font=global_font
        ).pack(side="left", padx=(0, 20))
        
        self.grade_var = ctk.StringVar(value="11")
        grade_11_btn = ctk.CTkRadioButton(
            grade_frame,
            text="Grade 11",
            variable=self.grade_var,
            value="11",
            font=global_font
        )
        grade_11_btn.pack(side="left", padx=20)
        
        grade_12_btn = ctk.CTkRadioButton(
            grade_frame,
            text="Grade 12",
            variable=self.grade_var,
            value="12",
            font=global_font
        )
        grade_12_btn.pack(side="left", padx=20)
        
        # Strand selection
        strand_frame = ctk.CTkFrame(academic_frame, fg_color="transparent")
        strand_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            strand_frame,
            text="Strand:*",
            font=global_font
        ).pack(side="left", padx=(0, 20))
        
        strands = ["ABM", "HE", "HUMMS", "ICT"]
        self.strand_var = ctk.StringVar(value=strands[0])
        
        for strand in strands:
            btn = ctk.CTkRadioButton(
                strand_frame,
                text=strand,
                variable=self.strand_var,
                value=strand,
                font=global_font
            )
            btn.pack(side="left", padx=20)
        
        # Section and Address
        detail_frame = ctk.CTkFrame(academic_frame, fg_color="transparent")
        detail_frame.pack(fill="x", padx=20, pady=10)
        
        left_detail = ctk.CTkFrame(detail_frame, fg_color="transparent")
        left_detail.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.section_entry = self.create_form_field(left_detail, "Section:*", global_font, "A")
        
        right_detail = ctk.CTkFrame(detail_frame, fg_color="transparent")
        right_detail.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.address_entry = ctk.CTkTextbox(
            right_detail,
            font=global_font,
            height=60,
            corner_radius=8,
            border_width=0,
            fg_color="#2B2B2B"
        )
        self.address_entry.pack(fill="x", pady=(25, 0))
        ctk.CTkLabel(
            right_detail,
            text="Address:*",
            font=global_font
        ).pack(anchor="w")
        
        # Action buttons
        button_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        button_frame.pack(pady=30)
        
        ctk.CTkButton(
            button_frame,
            text="← Back to List",
            width=150,
            height=40,
            corner_radius=10,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("StudentListPage")
        ).pack(side="left", padx=10)
        
        save_text = "Update Student" if self.edit_student_id else "Save Student"
        ctk.CTkButton(
            button_frame,
            text=save_text,
            width=150,
            height=40,
            corner_radius=10,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            command=self.save_student
        ).pack(side="left", padx=10)
        
        if self.edit_student_id:
            ctk.CTkButton(
                button_frame,
                text="View Medical Info",
                width=150,
                height=40,
                corner_radius=10,
                fg_color=SECONDARY,
                hover_color=SECONDARY[1],
                font=global_font,
                command=lambda: show_page("MedicalPage", self.edit_student_id)
            ).pack(side="left", padx=10)
            ctk.CTkButton(
                button_frame,
                text="Clear Form",
                width=100,
                height=40,
                corner_radius=10,
                fg_color=ERROR,
                hover_color=ERROR[1],
                font=global_font,
                command=self.clear_form
            ).pack(side="left", padx=10)
    
    def create_section(self, parent, title, font):
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=20)
        
        ctk.CTkLabel(
            section,
            text=title,
            font=font
        ).pack(anchor="w", padx=20, pady=(0, 10))
        
        separator = ctk.CTkFrame(section, fg_color="#333333", height=1)
        separator.pack(fill="x", padx=20)
        
        return section
    
    def create_form_field(self, parent, label, font, placeholder=""):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            frame,
            text=label,
            font=font
        ).pack(anchor="w")
        
        entry = ctk.CTkEntry(
            frame,
            font=font,
            height=40,
            corner_radius=8,
            placeholder_text=placeholder
        )
        entry.pack(fill="x", pady=(5, 0))
        
        return entry
    
    def create_combo_field(self, parent, label, values, font):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            frame,
            text=label,
            font=font
        ).pack(anchor="w")
        
        combo = ctk.CTkComboBox(
            frame,
            values=values,
            font=font,
            height=40,
            corner_radius=8,
            dropdown_fg_color=SURFACE_COLOR,
            button_color=PRIMARY[1],
            button_hover_color=HOVER[1]
        )
        combo.pack(fill="x", pady=(5, 0))
        combo.set(values[0])
        
        return combo
    
    def load_student_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE student_id = ?", (self.edit_student_id,))
        student = cur.fetchone()
        conn.close()
        
        if student:
            self.clear_form()
            
            field_mapping = [
                (self.last_name_entry, student[1]),  # last_name
                (self.first_name_entry, student[2]), # first_name
                (self.middle_name_entry, student[3] or ""), # middle_name
                (self.lrn_entry, student[10] or ""), # lrn
                (self.birthdate_entry, student[5]), # birthdate
                (self.guardian_entry, student[11]), # guardian_name
                (self.contact_entry, student[12]), # contact_number
                (self.section_entry, student[9]), # section
            ]
            
            for field, value in field_mapping:
                if value:
                    field.delete(0, "end")
                    field.insert(0, str(value))
            
            self.address_entry.delete("1.0", "end")
            self.address_entry.insert("1.0", student[13] or "")  # address
            
            self.gender_combo.set(student[4])  # gender
            self.grade_var.set(student[7])     # grade_level
            self.strand_var.set(student[8])    # strand
    
    def clear_form(self):
        entries = [
            self.last_name_entry, self.first_name_entry, self.middle_name_entry,
            self.lrn_entry, self.birthdate_entry, self.guardian_entry,
            self.contact_entry, self.section_entry
        ]
        
        for entry in entries:
            if hasattr(entry, 'delete'):
                entry.delete(0, "end")
        
        if hasattr(self, 'address_entry'):
            self.address_entry.delete("1.0", "end")
        
        self.gender_combo.set("Male")
        self.grade_var.set("11")
        self.strand_var.set("ABM")
        
        self.first_name_entry.focus_set()
    
    def save_student(self):
        data = {
            'last_name': self.last_name_entry.get().strip(),
            'first_name': self.first_name_entry.get().strip(),
            'middle_name': self.middle_name_entry.get().strip(),
            'gender': self.gender_combo.get(),
            'birthdate': self.birthdate_entry.get().strip(),
            'grade_level': self.grade_var.get(),
            'strand': self.strand_var.get(),
            'section': self.section_entry.get().strip(),
            'lrn': self.lrn_entry.get().strip(),
            'guardian_name': self.guardian_entry.get().strip(),
            'contact_number': self.contact_entry.get().strip(),
            'address': self.address_entry.get("1.0", "end-1c").strip()
        }
        
        required_fields = ['last_name', 'first_name', 'gender', 'birthdate', 
                          'grade_level', 'strand', 'section', 'guardian_name', 
                          'contact_number', 'address']
        
        missing_fields = [field for field in required_fields if not data[field]]
        if missing_fields:
            messagebox.showerror("Error", "Please fill in all required fields (*)")
            return
        
        age = calculate_age(data['birthdate'])
        if age is None:
            messagebox.showerror("Error", "Invalid birthdate format. Use YYYY-MM-DD")
            return
        
        data['age'] = age
        
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        try:
            if self.edit_student_id:
                cur.execute('''
                    UPDATE students SET 
                    last_name=?, first_name=?, middle_name=?, gender=?, 
                    birthdate=?, age=?, grade_level=?, strand=?, section=?, 
                    lrn=?, guardian_name=?, contact_number=?, address=?
                    WHERE student_id=?
                ''', (
                    data['last_name'], data['first_name'], data['middle_name'],
                    data['gender'], data['birthdate'], data['age'], 
                    data['grade_level'], data['strand'], data['section'],
                    data['lrn'], data['guardian_name'], data['contact_number'],
                    data['address'], self.edit_student_id
                ))
                message = "✅ Student updated successfully!"
            else:
                student_id = generate_student_id()
                cur.execute('''
                    INSERT INTO students (
                        student_id, last_name, first_name, middle_name, gender,
                        birthdate, age, grade_level, strand, section, lrn,
                        guardian_name, contact_number, address
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    student_id, data['last_name'], data['first_name'], data['middle_name'],
                    data['gender'], data['birthdate'], data['age'], data['grade_level'],
                    data['strand'], data['section'], data['lrn'], data['guardian_name'],
                    data['contact_number'], data['address']
                ))
                message = "✅ Student added successfully!"
            
            conn.commit()
            messagebox.showinfo("Success", message)
            show_page("StudentListPage")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save student: {str(e)}")
        finally:
            conn.close()

# ------------------------------------------------------------------
# Medical Page
# ------------------------------------------------------------------
class MedicalPage(ctk.CTkFrame):
    def __init__(self, parent, student_id=None):
        super().__init__(parent, fg_color=BG_COLOR)
        self.student_id = student_id
        self.create_widgets()
        if student_id:
            self.load_medical_data()
        else:
            self.show_student_selector()
    
    def create_widgets(self):
        self.scroll_container = CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.pack(fill="both", expand=True, padx=20, pady=20)
        self.scroll_container._scrollbar.configure(width=10)
        
    def show_student_selector(self):
        # Clear container
        for widget in self.scroll_container.winfo_children():
            widget.destroy()
        
        # Create fonts
        global_font = get_global_font()
        header_font = get_header_font()
        
        # Header
        header_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        header_frame.pack(pady=(0, 20), fill="x")
        
        ctk.CTkLabel(
            header_frame,
            text="🏥 Select Student for Medical Records",
            font=header_font
        ).pack(side="left")
        
        ctk.CTkButton(
            header_frame,
            text="← Back",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("DashboardPage")
        ).pack(side="right")
        
        # Student selection
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT student_id, first_name, last_name, grade_level, strand FROM students ORDER BY last_name")
        students = cur.fetchall()
        conn.close()
        
        if not students:
            ctk.CTkLabel(
                self.scroll_container,
                text="No students found. Please add students first.",
                font=global_font,
                text_color="#888888"
            ).pack(pady=50)
            return
        
        selection_frame = ctk.CTkFrame(
            self.scroll_container,
            fg_color=SURFACE_COLOR,
            corner_radius=16
        )
        selection_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            selection_frame,
            text="Select a student to view/edit medical records:",
            font=ctk.CTkFont(family="Segoe UI", size=14)
        ).pack(pady=20, padx=20, anchor="w")
        
        for student in students:
            student_id, first_name, last_name, grade, strand = student
            
            btn = ctk.CTkButton(
                selection_frame,
                text=f"{last_name}, {first_name} - Grade {grade} {strand}",
                font=global_font,
                height=40,
                corner_radius=8,
                fg_color="#2B2B2B",
                hover_color="#3B3B3B",
                anchor="w",
                command=lambda sid=student_id: show_page("MedicalPage", sid)
            )
            btn.pack(pady=5, padx=20, fill="x")
    
    def load_medical_form(self, student_info):
        # Clear container
        for widget in self.scroll_container.winfo_children():
            widget.destroy()
        
        # Create fonts
        global_font = get_global_font()
        header_font = get_header_font()
        section_font = ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        
        # Header with student info
        header_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        header_frame.pack(pady=(0, 20), fill="x")
        
        name = f"{student_info[0]} {student_info[1]}"
        info = f"Grade {student_info[2]} • {student_info[3]}"
        
        ctk.CTkLabel(
            header_frame,
            text=f"🏥 Medical Records - {name}",
            font=header_font
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_frame,
            text=info,
            font=global_font,
            text_color=PRIMARY[0]
        ).pack(side="left", padx=20)
        
        ctk.CTkButton(
            header_frame,
            text="← Back",
            width=100,
            height=35,
            corner_radius=8,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("MedicalPage")
        ).pack(side="right")
        
        # Medical form
        form_container = ctk.CTkFrame(
            self.scroll_container,
            fg_color=SURFACE_COLOR,
            corner_radius=16
        )
        form_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Basic Medical Information
        basic_frame = self.create_section(form_container, "🩺 Basic Medical Information", section_font)
        
        basic_cols = ctk.CTkFrame(basic_frame, fg_color="transparent")
        basic_cols.pack(fill="x", padx=20, pady=10)
        
        left_col = ctk.CTkFrame(basic_cols, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.blood_type_entry = self.create_form_field(left_col, "Blood Type:", global_font, "O+")
        self.allergies_entry = self.create_text_field(left_col, "Allergies:", global_font, 60, "List any allergies...")
        
        right_col = ctk.CTkFrame(basic_cols, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.conditions_entry = self.create_text_field(right_col, "Medical Conditions:", global_font, 60, "List any medical conditions...")
        self.medications_entry = self.create_text_field(right_col, "Current Medications:", global_font, 60, "List current medications...")
        
        # Emergency Contact Information
        emergency_frame = self.create_section(form_container, "🚨 Emergency Contact", section_font)
        
        emergency_cols = ctk.CTkFrame(emergency_frame, fg_color="transparent")
        emergency_cols.pack(fill="x", padx=20, pady=10)
        
        left_emergency = ctk.CTkFrame(emergency_cols, fg_color="transparent")
        left_emergency.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.emergency_contact_entry = self.create_form_field(left_emergency, "Emergency Contact Name:", global_font)
        self.emergency_phone_entry = self.create_form_field(left_emergency, "Emergency Phone:", global_font, "09123456789")
        
        right_emergency = ctk.CTkFrame(emergency_cols, fg_color="transparent")
        right_emergency.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.last_checkup_entry = self.create_form_field(right_emergency, "Last Checkup Date:", global_font, "YYYY-MM-DD")
        
        # Additional Notes
        notes_frame = self.create_section(form_container, "📝 Additional Notes", section_font)
        
        self.notes_entry = ctk.CTkTextbox(
            notes_frame,
            font=global_font,
            height=100,
            corner_radius=8,
            border_width=0,
            fg_color="#2B2B2B"
        )
        self.notes_entry.pack(padx=20, pady=10, fill="x")
        
        # Action buttons
        button_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        button_frame.pack(pady=30)
        
        ctk.CTkButton(
            button_frame,
            text="← Back to List",
            width=120,
            height=40,
            corner_radius=10,
            fg_color=SURFACE_COLOR,
            hover_color="#2A2A2A",
            font=global_font,
            command=lambda: show_page("StudentListPage")
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame,
            text="Save Medical Info",
            width=150,
            height=40,
            corner_radius=10,
            fg_color=SECONDARY,
            hover_color=SECONDARY[1],
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            command=self.save_medical_data
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame,
            text="View Student Info",
            width=150,
            height=40,
            corner_radius=10,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=global_font,
            command=lambda: show_page("StudentManagerPage", self.student_id)
        ).pack(side="left", padx=10)
    
    def create_section(self, parent, title, font):
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=20)
        
        ctk.CTkLabel(
            section,
            text=title,
            font=font
        ).pack(anchor="w", padx=20, pady=(0, 10))
        
        separator = ctk.CTkFrame(section, fg_color="#333333", height=1)
        separator.pack(fill="x", padx=20)
        
        return section
    
    def create_form_field(self, parent, label, font, placeholder=""):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            frame,
            text=label,
            font=font
        ).pack(anchor="w")
        
        entry = ctk.CTkEntry(
            frame,
            font=font,
            height=40,
            corner_radius=8,
            placeholder_text=placeholder
        )
        entry.pack(fill="x", pady=(5, 0))
        
        return entry
    
    def create_text_field(self, parent, label, font, height=40, placeholder=""):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            frame,
            text=label,
            font=font
        ).pack(anchor="w")
        
        textbox = ctk.CTkTextbox(
            frame,
            font=font,
            height=height,
            corner_radius=8,
            border_width=0,
            fg_color="#2B2B2B"
        )
        textbox.pack(fill="x", pady=(5, 0))
        
        return textbox
    
    def load_medical_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # Get student info
        cur.execute("SELECT first_name, last_name, grade_level, strand FROM students WHERE student_id = ?", 
                   (self.student_id,))
        student_info = cur.fetchone()
        
        if not student_info:
            conn.close()
            messagebox.showerror("Error", "Student not found")
            show_page("StudentListPage")
            return
        
        # Get medical records
        cur.execute("SELECT * FROM medical_records WHERE student_id = ?", (self.student_id,))
        record = cur.fetchone()
        conn.close()
        
        self.load_medical_form(student_info)
        
        if record:
            self.blood_type_entry.delete(0, "end")
            self.blood_type_entry.insert(0, record[2] or "")
            
            self.allergies_entry.delete("1.0", "end")
            self.allergies_entry.insert("1.0", record[3] or "")
            
            self.conditions_entry.delete("1.0", "end")
            self.conditions_entry.insert("1.0", record[4] or "")
            
            self.medications_entry.delete("1.0", "end")
            self.medications_entry.insert("1.0", record[5] or "")
            
            self.emergency_contact_entry.delete(0, "end")
            self.emergency_contact_entry.insert(0, record[6] or "")
            
            self.emergency_phone_entry.delete(0, "end")
            self.emergency_phone_entry.insert(0, record[7] or "")
            
            self.last_checkup_entry.delete(0, "end")
            self.last_checkup_entry.insert(0, record[8] or "")
            
            self.notes_entry.delete("1.0", "end")
            self.notes_entry.insert("1.0", record[9] or "")
    
    def save_medical_data(self):
        if not self.student_id:
            messagebox.showerror("Error", "No student selected")
            return
        
        data = {
            'blood_type': self.blood_type_entry.get().strip(),
            'allergies': self.allergies_entry.get("1.0", "end-1c").strip(),
            'medical_conditions': self.conditions_entry.get("1.0", "end-1c").strip(),
            'medications': self.medications_entry.get("1.0", "end-1c").strip(),
            'emergency_contact': self.emergency_contact_entry.get().strip(),
            'emergency_phone': self.emergency_phone_entry.get().strip(),
            'last_checkup': self.last_checkup_entry.get().strip(),
            'notes': self.notes_entry.get("1.0", "end-1c").strip()
        }
        
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        try:
            cur.execute("SELECT * FROM medical_records WHERE student_id = ?", (self.student_id,))
            existing = cur.fetchone()
            
            if existing:
                cur.execute('''
                    UPDATE medical_records SET 
                    blood_type=?, allergies=?, medical_conditions=?, medications=?,
                    emergency_contact=?, emergency_phone=?, last_checkup=?, notes=?
                    WHERE student_id=?
                ''', (
                    data['blood_type'], data['allergies'], data['medical_conditions'],
                    data['medications'], data['emergency_contact'], data['emergency_phone'],
                    data['last_checkup'], data['notes'], self.student_id
                ))
            else:
                cur.execute('''
                    INSERT INTO medical_records (
                        student_id, blood_type, allergies, medical_conditions,
                        medications, emergency_contact, emergency_phone,
                        last_checkup, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    self.student_id, data['blood_type'], data['allergies'],
                    data['medical_conditions'], data['medications'],
                    data['emergency_contact'], data['emergency_phone'],
                    data['last_checkup'], data['notes']
                ))
            
            conn.commit()
            messagebox.showinfo("Success", "✅ Medical records saved successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save medical records: {str(e)}")
        finally:
            conn.close()

# ------------------------------------------------------------------
# Application Setup and Main Loop
# ------------------------------------------------------------------
class SchoolInformationSystem:
    def __init__(self):
        self.root = ctk.CTk()
        self.setup_window()
        self.current_user = None
        
        # Create main container
        self.container = ctk.CTkFrame(self.root, fg_color=BG_COLOR)
        self.container.pack(fill="both", expand=True)
    
    def setup_window(self):
        self.root.title("🏫 FEPC School Information System")
        self.root.geometry("1300x750")
        self.root.minsize(1200, 650)
        self.root.configure(fg_color=BG_COLOR)
        
        # Center window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
    
    def show_page(self, page_name, *args):
        """Show a specific page in the container"""
        # Clear previous pages
        for widget in self.container.winfo_children():
            widget.destroy()
        
        # Create new page instance
        if page_name == "DashboardPage":
            page = DashboardPage(self.container, self.current_user)
        elif page_name == "StudentListPage":
            page = StudentListPage(self.container)
        elif page_name == "StudentManagerPage":
            page = StudentManagerPage(self.container, *args)
        elif page_name == "MedicalPage":
            page = MedicalPage(self.container, *args)
        
        page.pack(fill="both", expand=True)
    
    def on_login_success(self, staff_name):
        self.current_user = staff_name
        self.show_page("DashboardPage")
    
    def run(self):
        # Initialize database
        create_tables()
        
        # Show login window
        LoginWindow(self.root, self.on_login_success)
        
        # Start main loop
        self.root.mainloop()

# ------------------------------------------------------------------
# Global page navigation function
# ------------------------------------------------------------------
def show_page(page_name, *args):
    """Global function to show pages - needs to be set after app is created"""
    pass  # This will be replaced when the app is created

# ------------------------------------------------------------------
# Run the Application
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Starting FEPC School Information System...")
    print("📁 Data will be stored in 'school_data' folder")
    print("🔐 Default login: admin / admin123")
    print("\n" + "="*50)
    
    app = SchoolInformationSystem()
    
    # Set the global show_page function to use the app instance
    import sys
    module = sys.modules[__name__]
    module.show_page = app.show_page
    
    app.run()