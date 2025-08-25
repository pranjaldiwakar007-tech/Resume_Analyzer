AI Resume Analyzer

A smart, AI-powered resume analysis and generation system built with Python and Streamlit, designed to help candidates optimize their resumes, receive course recommendations, and improve their chances of landing a job.

🔹 Features
1. User Dashboard

Upload your resume in PDF format (supports up to 200MB).

Extracts Name, Email, Contact, Skills, Education, Experience, Certifications, LinkedIn URL.

Provides a resume score with section-wise feedback.

Suggests recommended skills and courses based on your current skillset.

Includes resume writing and interview tips via video recommendations.

2. Resume Generator

Create a professional resume with live HTML preview.

Add dynamic sections: Education, Experience, Projects, Technical Skills.

Download the generated resume as PDF.

3. Admin Panel

Secure login with hashed passwords.

View all user submissions and feedback.

Download reports as CSV.

4. Feedback System

Users can submit ratings and feedback on the application.

Admin can track user satisfaction and improve features.

🔹 Tech Stack

Frontend & Web App: Streamlit

Backend & Database: MySQL (via PyMySQL)

PDF Parsing: PyMuPDF (fitz)

Resume Parsing: Custom NLP + PyResparser

Data Visualization: Plotly (Radar Charts)

Password Security: Passlib (bcrypt)

PDF Generation: pdfkit + wkhtmltopdf

Other Libraries: Pandas, NLTK, Streamlit-tags, Python-dotenv

🔹 Installation

Clone the repository:

git clone https://github.com/pranjaldiwakar007-tech/Resume_Analyzer.git
cd Resume_Analyzer


Create a virtual environment (optional but recommended):

python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows


Install dependencies:

pip install -r requirements.txt


Install wkhtmltopdf for PDF generation:
Download link

Set up .env file with database credentials:

DB_HOST=your_host
DB_USER=your_user
DB_PASSWORD=your_password
DB_NAME=your_db_name


Run the app:

streamlit run App.py

🔹 Usage

Open the app in your browser at http://localhost:8501/.

Choose your role: User / Admin / Resume Generator / Feedback.

Follow on-screen instructions for uploading resumes, generating resumes, or submitting feedback.

🔹 Folder Structure
Resume_Analyzer/
│
├─ App.py                 # Main Streamlit app
├─ Logo/                  # Logo image
├─ Generated_Resumes/     # Saved PDFs from Resume Generator
├─ Uploaded_Resumes/      # Uploaded resumes
├─ Courses.py             # Course recommendations
├─ resume_evaluator.py    # Resume scoring & radar chart
├─ requirements.txt       # Python dependencies
└─ .env                   # Environment variables (not committed)


🔹 Contributing

Contributions are welcome!

Fork the repository

Create a new branch (git checkout -b feature/YourFeature)

Make your changes

Commit (git commit -m 'Add your feature')

Push (git push origin feature/YourFeature)

Open a Pull Request

🔹 License

This project is open-source. Feel free to use, modify, and distribute.

🔹 Author

Pranjal Diwakar
LinkedIn: https://www.linkedin.com/in/pranjaldiwakar007
 | GitHub

