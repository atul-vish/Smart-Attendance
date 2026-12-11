# <p align="center">🎓 Smart Attendance

### <p align="center">AI-Powered Attendance Management System Using Face Recognition

<p align="center">
  <a href="https://smart--attendance.streamlit.app/">
    <img src="https://img.shields.io/badge/LIVE_DEMO-Launch_Application-brightgreen?style=for-the-badge&logo=streamlit" alt="Live Demo">
  </a>
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Supabase-Database-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase">
</p>

<p align="center">
  <img src="assets/smart-attendance.png" alt="Smart Attendance Project Thumbnail" width="100%">
</p>

<p align="center">
  <b>Automating classroom attendance through computer vision and facial recognition.</b>
</p>

---

## Overview

**Smart Attendance** is an AI-powered attendance management platform designed to automate traditional classroom attendance using facial recognition and computer vision.

Instead of manually calling student names or marking attendance individually, teachers can upload a single classroom photograph. The system automatically detects multiple faces, identifies enrolled students, and generates attendance records for verification.

Students can also authenticate using facial recognition, access personalized attendance dashboards, track subject-wise attendance, and monitor their eligibility against the 75% attendance requirement.

Built using Python, Streamlit, dlib, and Supabase, Smart Attendance combines computer vision with cloud-based data management to simplify classroom administration.

## Key Features

### Teacher Module

- **Group Photo Attendance:** Upload one classroom photograph to detect and recognize multiple students automatically.
- **Automated Face Matching:** Match detected faces against students enrolled in the selected subject and section.
- **Attendance Verification:** Review recognition results before saving, with low-confidence matches flagged for verification.
- **Manual Attendance:** Mark students present or absent individually, with bulk attendance shortcuts.
- **Analytics Dashboard:** Monitor subject-wise attendance statistics, daily attendance trends, and low-attendance alerts.
- **Attendance Management:** View attendance records and export them as CSV files.
- **QR-Based Enrollment:** Generate unique QR codes for subjects to simplify student enrollment.

### Student Module

- **Facial Recognition Authentication:** Authenticate using facial recognition through a webcam or uploaded photograph.
- **Personalized Dashboard:** View attendance percentages across enrolled subjects.
- **Attendance History:** Access individual attendance records and subject-wise summaries.
- **75% Attendance Tracker:** Understand how many additional classes can be missed while maintaining the required attendance percentage.
- **Easy Subject Enrollment:** Join subjects by scanning QR codes or entering enrollment codes.

---

## How It Works

Smart Attendance follows a computer vision-based attendance workflow.

```text
              Student Registration
                       |
                       v
             Generate Face Encoding
                       |
                       v
              Store Encoding in DB
                       |
                       |
              Teacher Uploads
             Classroom Photograph
                       |
                       v
                 Face Detection
                     (HOG)
                       |
                       v
              Face Feature Encoding
                     (dlib)
                       |
                       v
             One-to-One Face Matching
                       |
                       v
              Attendance Verification
                       |
                       v
              Teacher Reviews Results
                       |
                       v
             Save Attendance Records
                       |
                       v
                Supabase Database
```

### Recognition Pipeline

1. **Student Registration:** Students register their facial data. The system generates and stores a 128-dimensional facial encoding.
2. **Image Upload:** The teacher uploads a classroom photograph and selects the relevant subject.
3. **Face Detection:** HOG-based detection identifies individual faces in the uploaded photograph.
4. **Face Encoding:** Detected faces are converted into numerical feature representations using dlib.
5. **Face Matching:** The system compares detected face encodings with enrolled students and performs one-to-one matching.
6. **Attendance Verification:** Recognition results are displayed for teacher review, with low-confidence matches flagged.
7. **Database Synchronization:** Verified attendance records are saved to Supabase.

**Privacy Consideration:** Classroom photographs are processed in memory and are not stored by the application. The system stores numerical facial encodings rather than original registration photographs.

---

## System Architecture

The application is organized into four primary components.

| Component             | Responsibility                                    | Technology           |
| --------------------- | ------------------------------------------------- | -------------------- |
| Presentation Layer    | Multipage interface and dashboards                | Streamlit            |
| Computer Vision Layer | Face detection, encoding, and recognition         | Python, dlib         |
| Data Management Layer | Student, teacher, subject, and attendance records | Supabase, PostgreSQL |
| Analytics Layer       | Data processing, visualization, and reporting     | Pandas, Altair       |

---

## Technology Stack

| Category               | Technology                    |
| ---------------------- | ----------------------------- |
| Programming Language   | Python                        |
| Frontend Framework     | Streamlit                     |
| Face Recognition       | dlib, face_recognition_models |
| Face Detection         | HOG                           |
| Database               | Supabase                      |
| Database Engine        | PostgreSQL                    |
| Teacher Authentication | bcrypt                        |
| Student Authentication | Facial Recognition            |
| Data Processing        | Pandas                        |
| Data Visualization     | Altair                        |
| QR Code Generation     | qrcode, Pillow                |
| Deployment             | Streamlit Community Cloud     |

---

## Database Design

The application uses Supabase with PostgreSQL for persistent data management.

### Core Database Tables

| Table              | Description                                      |
| ------------------ | ------------------------------------------------ |
| `teachers`         | Stores teacher account information               |
| `students`         | Stores student profiles and facial encodings     |
| `subjects`         | Maintains subject information                    |
| `subject_students` | Manages student-subject enrollment relationships |
| `attendance_logs`  | Stores attendance records                        |

Additional database configuration is provided through `add_join_code.sql`.

---

## Getting Started

Follow these instructions to run the project locally.

### Prerequisites

- Python installed
- Git installed
- A Supabase account
- A configured Supabase project

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-attendance
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Secrets

Create a `.streamlit/secrets.toml` file in the project root.

Add your Supabase configuration:

```toml
SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_SUPABASE_SECRET_KEY"
APP_URL = "http://localhost:8501"
```

Refer to `.streamlit/secrets.toml.example` for the configuration template.

**Security Note:** Never commit your actual Supabase secret key or other sensitive credentials to GitHub.

### 4. Configure the Database

Create the following tables in your Supabase PostgreSQL database:

- `teachers`
- `students`
- `subjects`
- `subject_students`
- `attendance_logs`

Run the provided SQL configuration script:

```text
add_join_code.sql
```

### 5. Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

---

## Live Deployment

The application is deployed using **Streamlit Community Cloud**.

\<p align="center">
&#x20; \<a href="[https://smart--attendance.streamlit.app/](https://smart--attendance.streamlit.app/)">
&#x20;   \<img src="[https://img.shields.io/badge/🚀\_Try_Smart_Attendance-Live_Demo-16A34A?style=for-the-badge](https://img.shields.io/badge/🚀_Try_Smart_Attendance-Live_Demo-16A34A?style=for-the-badge)" alt="Try Live Application">
&#x20; \</a>
\</p>

**Live Application:** [https://smart--attendance.streamlit.app/](https://smart--attendance.streamlit.app/)

For additional deployment instructions and configuration details, refer to [`DEPLOY.md`](DEPLOY.md).

---

## Privacy, Security & Limitations

Smart Attendance incorporates privacy-conscious data handling practices.

- Original classroom photographs are processed in memory and are not stored.
- Facial encodings are stored instead of original registration photographs.
- Teacher passwords are handled using bcrypt.
- Supabase credentials are maintained through application secrets.
- Recognition accuracy depends on image quality, lighting, face visibility, and camera angle.
- Students must register their facial data before they can be recognized.
- Low-confidence recognition results should be reviewed by the teacher before attendance is saved.

**Important:** Facial recognition is not infallible. Teacher verification is retained to reduce the risk of incorrect attendance records.

---

## Future Enhancements

Potential directions for extending the platform include:

- Improved facial recognition under challenging lighting conditions.
- Face liveness detection for stronger identity verification.
- Advanced attendance analytics and automated reporting.
- Role-based access control and enhanced audit logging.
- Improved scalability for larger institutions and multiple classrooms.
- More comprehensive biometric-data protection mechanisms.

---

## 👨‍💻 Author

**Atul Vishwakarma**

B.Tech – Computer Science & Engineering (Artificial Intelligence)  
SAGE University, Indore

<p>
  <a href="https://github.com/atul-vish">
    <img src="https://img.shields.io/badge/GitHub-atul--vish-181717?style=for-the-badge&logo=github" alt="GitHub">
  </a>
  <a href="https://g.dev/atul2005">
    <img src="https://img.shields.io/badge/Google_Developer-Profile-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Google Developer Profile">
  </a>
</p>

---

## License

This project is available for educational and development purposes. Add an appropriate open-source license to the repository before distributing it.
