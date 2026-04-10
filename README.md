# 🎓 SmartAttend — QR-Based Attendance System

> Built with Python · Flask · SQLite · jsQR  
> VidCreators P.S.C. | @8bitsofmyday | Delhi/NCR

---

## 📁 Project Structure

```
smart_attendance/
├── app.py                  ← Flask app entry point
├── config.py               ← App config (DB, secret key, mail)
├── requirements.txt        ← Python dependencies
├── database.db             ← SQLite DB (auto-created on first run)
├── setup.bat               ← Windows one-click setup
├── setup.sh                ← Linux/Mac one-click setup
│
├── models/
│   └── models.py           ← All DB functions (CRUD)
│
├── routes/
│   ├── auth.py             ← Login / Logout
│   ├── admin.py            ← Admin: manage students, QR generation
│   ├── attendance.py       ← Teacher: scan QR, mark attendance (API)
│   ├── report.py           ← Reports + Excel download
│   └── student.py          ← Student: view own attendance %
│
├── static/
│   ├── css/style.css       ← Custom CSS
│   └── qrcodes/            ← Auto-generated QR images stored here
│
└── templates/
    ├── base.html           ← Common layout (navbar, footer, alerts)
    ├── login.html          ← Login page (all roles)
    ├── admin_dashboard.html← Student list + QR management
    ├── add_student.html    ← Add student form
    ├── view_qr.html        ← View/print QR for a student
    ├── teacher_dashboard.html ← Teacher home
    ├── attendance_scan.html   ← Live webcam QR scanner
    ├── report.html            ← Attendance report with filters
    └── student_portal.html    ← Student's own attendance view
```

---

## ⚡ Quick Start

### Windows
```bash
# Double-click setup.bat  OR run manually:
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Linux / Mac
```bash
chmod +x setup.sh
./setup.sh
# OR manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open browser: **http://127.0.0.1:5000**

---

## 🔑 Default Login Credentials

| Role    | Username  | Password    |
|---------|-----------|-------------|
| Admin   | `admin`   | `admin123`  |
| Teacher | `teacher` | `teacher123`|
| Student | (set when adding student) | (set when adding student) |

---

## 🗂️ Database Tables

### users
| Column   | Type    | Description               |
|----------|---------|---------------------------|
| id       | INTEGER | Primary key               |
| username | TEXT    | Login username            |
| password | TEXT    | bcrypt hashed password    |
| role     | TEXT    | admin / teacher / student |

### students
| Column       | Type    | Description              |
|--------------|---------|--------------------------|
| id           | INTEGER | Primary key              |
| name         | TEXT    | Student full name        |
| roll_no      | TEXT    | College roll number      |
| branch       | TEXT    | CSE / IT / ECE etc.      |
| year         | INTEGER | 1st–4th year             |
| qr_code_path | TEXT    | Path to QR image file    |
| user_id      | INTEGER | FK → users table         |

### attendance
| Column     | Type    | Description               |
|------------|---------|---------------------------|
| id         | INTEGER | Primary key               |
| student_id | INTEGER | FK → students table       |
| subject    | TEXT    | Subject name              |
| date       | DATE    | YYYY-MM-DD                |
| time       | TIME    | HH:MM:SS                  |
| status     | TEXT    | Present / Absent          |

---

## 🌐 URL Routes

| URL                         | Method | Who         | What                        |
|-----------------------------|--------|-------------|-----------------------------|
| `/login`                    | GET/POST| All        | Login page                  |
| `/logout`                   | GET    | All         | Logout                      |
| `/admin/`                   | GET    | Admin       | Student list dashboard      |
| `/admin/add_student`        | GET/POST| Admin      | Add student + generate QR   |
| `/admin/delete_student/<id>`| POST   | Admin       | Delete student              |
| `/admin/qr/<id>`            | GET    | Admin       | View student QR             |
| `/admin/download_qr/<id>`   | GET    | Admin       | Download QR as PNG          |
| `/attendance/dashboard`     | GET    | Teacher     | Teacher home                |
| `/attendance/scan`          | GET    | Teacher     | Live QR scanner page        |
| `/attendance/mark`          | POST   | Teacher(API)| Mark attendance (JSON)      |
| `/attendance/live_list`     | GET    | Teacher(API)| Real-time present list      |
| `/reports/`                 | GET    | Teacher/Admin| Filterable report          |
| `/reports/download`         | GET    | Teacher/Admin| Excel download             |
| `/student/portal`           | GET    | Student     | Own attendance %            |

---

## 🔒 Anti-Proxy Logic

- Each student has a **unique QR** containing their database ID  
- On scan, system checks: `student_id + subject + date` — if already exists → **rejected**
- No duplicate entries possible for the same session

---

## 📦 Dependencies

```
flask, flask-login, flask-mail
bcrypt
qrcode[pil], Pillow
pandas, openpyxl
jsQR (CDN — no install needed)
Bootstrap 5 (CDN)
```

---

## 🚀 Future Upgrades

| Feature            | How                                      |
|--------------------|------------------------------------------|
| Face Recognition   | OpenCV + DeepFace                        |
| Mobile App         | React Native / Flutter                   |
| WhatsApp Alerts    | Twilio API                               |
| Charts Dashboard   | Chart.js / Plotly                        |
| MySQL Support      | Replace sqlite3 with SQLAlchemy + MySQL  |

---

Made with ❤️ by VidCreators P.S.C. |Manish Kumar
