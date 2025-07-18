import streamlit as st
import pandas as pd
import base64,random
import time,datetime
import spacy
import re
import pdfkit
import os
from resume_evaluator import evaluate_resume, show_radar_chart  # assuming you've placed evaluator in a separate file
from dotenv import load_dotenv
from passlib.context import CryptContext
from sqlalchemy import create_engine
load_dotenv()
# Create a password context for hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    """Hashes a plain-text password."""
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    """Verifies a plain-text password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)
# -----------------------------
def extract_resume_data(text, uploaded_file):
    lines = [line.strip() for line in text.split('\n') if line.strip()]

    filename = uploaded_file.name if hasattr(uploaded_file, "name") else "unknown"
    file_size = uploaded_file.size if hasattr(uploaded_file, "size") else 0

    # Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    email = email_match.group(0) if email_match else None

    # Phone
    phone_match = re.search(r'(\+91[\-\s]?)?[0]?[789]\d{9}', text)
    phone = phone_match.group(0) if phone_match else None

    # Name
    name = None
    for line in lines[:10]:
        if line.replace(" ", "").isalpha() and line.istitle() and 2 <= len(line.split()) <= 3:
            name = line.strip()
            break
    if not name and email:
        username = email.split('@')[0]
        name_parts = re.split(r'\.|_|-', username)
        name = ' '.join(part.capitalize() for part in name_parts if part.isalpha())

    # Skills
    skills_keywords = ['python', 'java', 'c++', 'sql', 'machine learning', 'deep learning',
                       'django', 'flask', 'html', 'css', 'javascript']
    skills = [kw for kw in skills_keywords if kw.lower() in text.lower()]

    # Experience & Education (lightweight logic)
    experience = [line for line in lines if any(k in line.lower() for k in ['intern', 'project', 'developed'])]
    education = [line for line in lines if any(k in line.lower() for k in ['school', 'college', 'institute', 'university', 'cgpa', 'gpa'])]
    certifications = [line for line in lines if 'certificate' in line.lower()]

    # LinkedIn
    linkedin_match = re.search(r'(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9\-_/]+', text)
    linkedin = linkedin_match.group(0) if linkedin_match else None

    # Page count
    num_pages = text.count("") + 1 if "" in text else 1

    return {
        "name": name or "Not Found",
        "email": email or "Not Found",
        "mobile_number": phone or "Not Found",
        "skills": skills,
        "no_of_pages": num_pages,
        "pages": num_pages,
        "file_size": file_size,
        "filename": filename,
        "linkedin": linkedin or "Not Found",
        "text": text,
        "education": education,
        "experience": experience,
        "certifications": certifications
    }

#libraries to parse the resume pdf files
from pyresparser import ResumeParser
from pdfminer3.layout import LAParams, LTTextBox
from pdfminer3.pdfpage import PDFPage
from pdfminer3.pdfinterp import PDFResourceManager
from pdfminer3.pdfinterp import PDFPageInterpreter
from pdfminer3.converter import TextConverter
import io,random
from streamlit_tags import st_tags
from PIL import Image
import pymysql
from Courses import ds_course,web_course,android_course,ios_course,uiux_course,resume_videos,interview_videos
import plotly.express as px #to create visualisations at the admin session 
import nltk
nltk.download('stopwords')


def fetch_yt_video(link):
    return "Watch this helpful video 👉"


def get_table_download_link(df,filename,text):
    """Generates a link allowing the data in a given panda dataframe to be downloaded
    in:  dataframe
    out: href string
    """
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()  # some strings <-> bytes conversions necessary here
    # href = f'<a href="data:file/csv;base64,{b64}">Download Report</a>'
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{text}</a>'
    return href
import fitz  # PyMuPDF

def pdf_reader(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text.strip()
    except Exception as e:
        print("❌ PDF Reader Error:", e)
        return ""
    text = pdf_reader("Mohak Singh Resume.pdf")
    print("Extracted Text Length:", len(text))


def show_pdf(file_path):
    with open(file_path, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')
    # pdf_display = f'<embed src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf">'
    pdf_display = F'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)

def course_recommender(course_list):
    st.subheader("**Courses & Certificates Recommendations 🎓**")
    c = 0
    rec_course = []
    no_of_reco = st.slider('Choose Number of Course Recommendations:', 1, 10, 5)
    random.shuffle(course_list)
    for c_name, c_link in course_list:
        c += 1
        st.markdown(f"({c}) [{c_name}]({c_link})")
        rec_course.append(c_name)
        if c == no_of_reco:
            break
    return rec_course


#CONNECT TO DATABASE

connection = pymysql.connect(host='localhost',user='root',password='Bhakbe@007',db='cv')
cursor = connection.cursor()

def insert_data(name,email,res_score,timestamp,no_of_pages,reco_field,cand_level,skills,recommended_skills,courses):
    DB_table_name = 'user_data'
    insert_sql = "insert into " + DB_table_name + """
    values (0,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    rec_values = (name, email, str(res_score), timestamp,str(no_of_pages), reco_field, cand_level, skills,recommended_skills,courses)
    cursor.execute(insert_sql, rec_values)
    connection.commit()

st.set_page_config(
   page_title="AI Resume Analyzer",
   page_icon='./Logo/Resume_logo.jpg',
)

def initialize_database():
    # Step 1: Connect without DB and create it if needed
    temp_conn = pymysql.connect(host='localhost', user='root', password='Bhakbe@007')
    temp_cursor = temp_conn.cursor()
    temp_cursor.execute("CREATE DATABASE IF NOT EXISTS CV")
    temp_conn.commit()
    temp_cursor.close()
    temp_conn.close()

    # Step 2: Connect to newly created DB
    connection = pymysql.connect(host='localhost', user='root', password='Bhakbe@007', db='CV')
    cursor = connection.cursor()

    # Step 3: Create tables if not exists
    create_user_table = """
    CREATE TABLE IF NOT EXISTS user_data (
        ID INT NOT NULL AUTO_INCREMENT,
        Name VARCHAR(500) NOT NULL,
        Email_ID VARCHAR(500) NOT NULL,
        resume_score VARCHAR(8) NOT NULL,
        Timestamp VARCHAR(50) NOT NULL,
        Page_no VARCHAR(5) NOT NULL,
        Predicted_Field BLOB NOT NULL,
        User_level BLOB NOT NULL,
        Actual_skills BLOB NOT NULL,
        Recommended_skills BLOB NOT NULL,
        Recommended_courses BLOB NOT NULL,
        PRIMARY KEY (ID)
    );
    """
    cursor.execute(create_user_table)

    create_admin_table = """
    CREATE TABLE IF NOT EXISTS admin_data (
        ID INT NOT NULL AUTO_INCREMENT,
        Username VARCHAR(100) NOT NULL UNIQUE,
        PasswordHash VARCHAR(500) NOT NULL,
        PRIMARY KEY (ID)
    );
    """
    cursor.execute(create_admin_table)

    create_feedback_table = """
    CREATE TABLE IF NOT EXISTS feedback (
        ID INT NOT NULL AUTO_INCREMENT,
        Name VARCHAR(100),
        Email VARCHAR(100),
        OverallExperience INT,
        LayoutRating INT,
        UsabilityRating INT,
        AnalysisRating INT,
        GeneratorRating INT,
        PerformanceRating INT,
        Feedback TEXT,
        Timestamp VARCHAR(50),
        PRIMARY KEY(ID)
    );
    """
    cursor.execute(create_feedback_table)

    connection.commit()
    return connection, cursor

def run():
    connection, cursor = initialize_database()
    img = Image.open('./Logo/Resume_logo.jpg')
    st.image(img)
    st.title("AI Resume Analyser")
    st.sidebar.markdown("# Choose User")
    activities = ["User", "Admin", "Resume Generator", "Feedback 📝"]
    choice = st.sidebar.selectbox("Choose among the given options:", activities)
    link = '[©Developed by Pranjal Diwakar](https://www.linkedin.com/in/pranjaldiwakar007/ )'
    st.sidebar.markdown(link, unsafe_allow_html=True)

    if choice == 'User':
        # Your existing User logic remains unchanged
        st.markdown('''<h5 style='text-align: left; color: #021659;'> Upload your resume, and get smart recommendations</h5>''',
                    unsafe_allow_html=True)
        pdf_file = st.file_uploader("Choose your Resume", type=["pdf"])
        if pdf_file is not None:
            with st.spinner('Uploading your Resume...'):
                time.sleep(4)
            save_image_path = './Uploaded_Resumes/'+pdf_file.name
            with open(save_image_path, "wb") as f:
                f.write(pdf_file.getbuffer())
            show_pdf(save_image_path)
            resume_text = pdf_reader(save_image_path)
            # print("Extracted Text Length:", len(resume_text))  # ✅ For debug
            resume_data = extract_resume_data(resume_text,pdf_file)     # ✅ Pass text, not path

            if resume_data:
                resume_text = pdf_reader(save_image_path)
                st.header("**Resume Analysis**")
                st.success("Hello "+ resume_data['name'])
                st.subheader("**Your Basic info**")
                try:
                    st.text('Name: '+resume_data['name'])
                    st.text('Email: ' + resume_data['email'])
                    st.text('Contact: ' + resume_data['mobile_number'])
                    st.text('Resume pages: '+str(resume_data['no_of_pages']))
                except:
                    pass
                cand_level = ''
                if resume_data['no_of_pages'] == 1:
                    cand_level = "Fresher"
                    st.markdown( '''<h4 style='text-align: left; color: #d73b5c;'>You are at Fresher level!</h4>''',unsafe_allow_html=True)
                elif resume_data['no_of_pages'] == 2:
                    cand_level = "Intermediate"
                    st.markdown('''<h4 style='text-align: left; color: #1ed760;'>You are at intermediate level!</h4>''',unsafe_allow_html=True)
                elif resume_data['no_of_pages'] >=3:
                    cand_level = "Experienced"
                    st.markdown('''<h4 style='text-align: left; color: #fba171;'>You are at experience level!''',unsafe_allow_html=True)

                keywords = st_tags(label='### Your Current Skills',
                text='See our skills recommendation below',
                    value=resume_data['skills'],key = '1  ')
                ds_keyword = ['tensorflow','keras','pytorch','machine learning','deep Learning','flask','streamlit']
                web_keyword = ['react', 'django', 'node jS', 'react js', 'php', 'laravel', 'magento', 'wordpress',
                               'javascript', 'angular js', 'c#', 'flask']
                android_keyword = ['android','android development','flutter','kotlin','xml','kivy']
                ios_keyword = ['ios','ios development','swift','cocoa','cocoa touch','xcode']
                uiux_keyword = ['ux','adobe xd','figma','zeplin','balsamiq','ui','prototyping','wireframes','storyframes','adobe photoshop','photoshop','editing','adobe illustrator','illustrator','adobe after effects','after effects','adobe premier pro','premier pro','adobe indesign','indesign','wireframe','solid','grasp','user research','user experience']
                recommended_skills = []
                reco_field = ''
                rec_course = ''

                for i in resume_data['skills']:
                    if i.lower() in ds_keyword:
                        reco_field = 'Data Science'
                        st.success("** Our analysis says you are looking for Data Science Jobs.**")
                        recommended_skills = ['Data Visualization','Predictive Analysis','Statistical Modeling','Data Mining','Clustering & Classification','Data Analytics','Quantitative Analysis','Web Scraping','ML Algorithms','Keras','Pytorch','Probability','Scikit-learn','Tensorflow',"Flask",'Streamlit']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '2')
                        st.markdown('''<h4 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job</h4>''',unsafe_allow_html=True)
                        rec_course = course_recommender(ds_course)
                        break
                    elif i.lower() in web_keyword:
                        reco_field = 'Web Development'
                        st.success("** Our analysis says you are looking for Web Development Jobs **")
                        recommended_skills = ['React','Django','Node JS','React JS','php','laravel','Magento','wordpress','Javascript','Angular JS','c#','Flask','SDK']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '3')
                        st.markdown('''<h4 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h4>''',unsafe_allow_html=True)
                        rec_course = course_recommender(web_course)
                        break
                    elif i.lower() in android_keyword:
                        reco_field = 'Android Development'
                        st.success("** Our analysis says you are looking for Android App Development Jobs **")
                        recommended_skills = ['Android','Android development','Flutter','Kotlin','XML','Java','Kivy','GIT','SDK','SQLite']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '4')
                        st.markdown('''<h4 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h4>''',unsafe_allow_html=True)
                        rec_course = course_recommender(android_course)
                        break
                    elif i.lower() in ios_keyword:
                        reco_field = 'IOS Development'
                        st.success("** Our analysis says you are looking for IOS App Development Jobs **")
                        recommended_skills = ['IOS','IOS Development','Swift','Cocoa','Cocoa Touch','Xcode','Objective-C','SQLite','Plist','StoreKit',"UI-Kit",'AV Foundation','Auto-Layout']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '5')
                        st.markdown('''<h4 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h4>''',unsafe_allow_html=True)
                        rec_course = course_recommender(ios_course)
                        break
                    elif i.lower() in uiux_keyword:
                        reco_field = 'UI-UX Development'
                        st.success("** Our analysis says you are looking for UI-UX Development Jobs **")
                        recommended_skills = ['UI','User Experience','Adobe XD','Figma','Zeplin','Balsamiq','Prototyping','Wireframes','Storyframes','Adobe Photoshop','Editing','Illustrator','After Effects','Premier Pro','Indesign','Wireframe','Solid','Grasp','User Research']
                        recommended_keywords = st_tags(label='### Recommended skills for you.',
                        text='Recommended skills generated from System',value=recommended_skills,key = '6')
                        st.markdown('''<h4 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h4>''',unsafe_allow_html=True)
                        rec_course = course_recommender(uiux_course)
                        break

                ts = time.time()
                cur_date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                cur_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                timestamp = str(cur_date+'_'+cur_time)
                st.subheader("**Resume Tips & Ideas 💡**")


            if resume_data:
                st.subheader("🔍 **Analyzing Resume Sections...**")
                # score_breakdown, resume_score = evaluate_resume(resume_data)
                job_keywords = ['python', 'flask', 'react', 'firebase', 'nodejs', 'intern', 'sql', 'backend', 'javascript']
                score_breakdown, resume_score = evaluate_resume(resume_data, job_keywords)

                # 🚦 Feedback per section
                for section, score in score_breakdown.items():
                    if score >= 8:
                        st.markdown(f"✔️ **{section}: Excellent ({score}/10)**")
                    elif score >= 5:
                        st.markdown(f"⚠️ **{section}: Fair, could be improved ({score}/10)**")
                    else:
                        st.markdown(f"❌ **{section}: Needs serious improvement ({score}/10)**")

                # 📊 Progress bar
                st.subheader("**Final Resume Score📝**")
                st.markdown("""
                    <style>
                        .stProgress > div > div > div > div {
                            background-color: #1db954;
                        }
                    </style>
                """, unsafe_allow_html=True)

                my_bar = st.progress(0)
                score_counter = 0
                for pct in range(resume_score):
                    time.sleep(0.01)  # faster
                    score_counter += 1
                    my_bar.progress(pct + 1)

                # 🎯 Final score display
                st.success(f"🎯 **Your Resume Score: {resume_score} / 110**")

                # 🎖 Badge
                if resume_score >= 90:
                    badge = "🟢 Excellent"
                elif resume_score >= 75:
                    badge = "🟡 Good"
                elif resume_score >= 60:
                    badge = "🟠 Average"
                else:
                    badge = "🔴 Needs Improvement"
                st.markdown(f"### 📌 **Final Verdict: {badge}**")

                # 📈 Radar chart
                radar_fig = show_radar_chart(score_breakdown)
                st.plotly_chart(radar_fig, use_container_width=True)

                # 💾 Insert into database
                insert_data(
                    resume_data['name'], resume_data['email'], str(resume_score), timestamp,
                    str(resume_data['no_of_pages']), reco_field, cand_level, str(resume_data['skills']),
                    str(recommended_skills), str(rec_course)
                )
                connection.commit()

                # 📽️ Videos
                st.header("📚 **Helpful Resources**")
                st.subheader("💡 **Resume Writing Tips**")
                resume_vid = random.choice(resume_videos)
                st.video(resume_vid)

                st.subheader("💼 **Interview Tips**")
                interview_vid = random.choice(interview_videos)
                int_vid_title = fetch_yt_video(interview_vid)
                st.subheader(f"✅ **{int_vid_title}**")
                st.video(interview_vid)

                
            else:
                st.error('Something went wrong..')

    elif choice == 'Resume Generator':
        st.header("📄 Resume Forge")
        st.markdown("Create a professional resume with a live preview.")

        # --- 1. INITIALIZE A FLAT SESSION STATE ---
        # Using simple keys is more reliable for this kind of live update
        if 'pi_name' not in st.session_state: st.session_state.pi_name = ""
        if 'pi_email' not in st.session_state: st.session_state.pi_email = ""
        if 'pi_phone' not in st.session_state: st.session_state.pi_phone = ""
        if 'pi_linkedin' not in st.session_state: st.session_state.pi_linkedin = ""
        if 'pi_github' not in st.session_state: st.session_state.pi_github = ""
        
        if 'education' not in st.session_state: st.session_state.education = []
        if 'experience' not in st.session_state: st.session_state.experience = []
        if 'projects' not in st.session_state: st.session_state.projects = []
        if 'skills_tech' not in st.session_state: st.session_state.skills_tech = ""

        # --- 2. CALLBACKS FOR DYNAMIC LISTS ---
        def add_item(section):
            st.session_state[section].append({'id': random.random()}) # Add a unique id for widgets

        def remove_item(section, index):
            if len(st.session_state[section]) > index:
                st.session_state[section].pop(index)

        # --- 3. THE LIVE PREVIEW HTML GENERATOR ---
        # This function now reads from the flat session state keys
        def generate_html_preview(state):
            # Helper to get values from the dynamic lists
            def get_list_val(list_state, index, key, default=""):
                try: return list_state[index].get(key, default)
                except IndexError: return default

            html_template = f"""
            <!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Lato:wght@400;700&display=swap');
                @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css');
                body {{ font-family: 'Lato', sans-serif; color: #333; line-height: 1.5; }}
                .resume-container {{ max-width: 800px; margin: auto; padding: 20px; border: 1px solid #eee; }}
                .header h1 {{ font-size: 2.2em; text-align: center; margin-bottom: 5px; }}
                .contact-info {{ text-align: center; font-size: 0.9em; margin-bottom: 20px; }}
                .contact-info span {{ margin: 0 10px; }} .contact-info a {{ text-decoration: none; color: #333; }}
                .contact-info i {{ margin-right: 5px; }} .section-title {{ font-size: 1.3em; font-weight: 700; border-bottom: 2px solid #333; padding-bottom: 5px; margin-bottom: 15px; }}
                .entry {{ margin-bottom: 15px; }} .entry-header, .entry-row {{ display: flex; justify-content: space-between; align-items: flex-start; }}
                .entry-title {{ font-weight: 700; }} .entry-date {{ text-align: right; color: #555; }}
                .entry-details {{ font-style: italic; color: #555; }} .entry ul {{ margin-top: 5px; padding-left: 20px; }}
                .skills-grid {{ display: grid; grid-template-columns: 120px 1fr; gap: 5px 15px; }}
            </style></head><body><div class="resume-container">
                <div class="header"><h1>{state.get('pi_name', 'Your Name')}</h1><div class="contact-info">
                    <span><i class="fas fa-envelope"></i> <a href="mailto:{state.get('pi_email')}">{state.get('pi_email')}</a></span>
                    <span><i class="fas fa-phone"></i> {state.get('pi_phone')}</span>
                    <span><i class="fab fa-linkedin"></i> <a href="{state.get('pi_linkedin')}">LinkedIn</a></span>
                    <span><i class="fab fa-github"></i> <a href="{state.get('pi_github')}">GitHub</a></span>
                </div></div>
                <div class="section"><div class="section-title">Education</div>{''.join([f'''<div class="entry"><div class="entry-row"><div style="flex: 2;"><strong>{get_list_val(state.education, i, f'edu_institution_{i}')}</strong></div><div style="flex: 2;" class="entry-details">{get_list_val(state.education, i, f'edu_degree_{i}')}</div><div style="flex: 1;" class="entry-date">{get_list_val(state.education, i, f'edu_date_{i}')}</div></div></div>''' for i, edu in enumerate(state.education)])}</div>
                <div class="section"><div class="section-title">Experience</div>{''.join([f'''<div class="entry"><div class="entry-header"><span class="entry-title">{get_list_val(state.experience, i, f'exp_role_{i}')}</span><span class="entry-date">{get_list_val(state.experience, i, f'exp_date_{i}')}</span></div><div class="entry-details">{get_list_val(state.experience, i, f'exp_company_{i}')}</div><ul>{''.join([f'<li>{line}</li>' for line in get_list_val(state.experience, i, f'exp_desc_{i}', '').splitlines() if line.strip()])}</ul></div>''' for i, exp in enumerate(state.experience)])}</div>
                <div class="section"><div class="section-title">Projects</div>{''.join([f'''<div class="entry"><div class="entry-header"><span class="entry-title">{get_list_val(state.projects, i, f'proj_title_{i}')}</span></div><div class="entry-details">Tech: {get_list_val(state.projects, i, f'proj_tech_{i}')}</div><ul>{''.join([f'<li>{line}</li>' for line in get_list_val(state.projects, i, f'proj_desc_{i}', '').splitlines() if line.strip()])}</ul></div>''' for i, proj in enumerate(state.projects)])}</div>
                <div class="section"><div class="section-title">Skills</div><div class="skills-grid">{''.join([f"<strong>{item.split(':')[0]}:</strong><span>{item.split(':', 1)[1].strip() if ':' in item else ''}</span>" for item in state.get('skills_tech', '').splitlines() if item.strip()])}</div></div>
            </div></body></html>"""
            return html_template

        # --- 4. THE UI LAYOUT ---
        form_col, preview_col = st.columns([1, 1], gap="large")
        with form_col:
            st.subheader("Your Information")
            with st.expander("👤 Personal Information", expanded=True):
                st.text_input("Full Name", key="pi_name")
                c1, c2 = st.columns(2)
                c1.text_input("Email", key="pi_email")
                c2.text_input("Phone", key="pi_phone")
                st.text_input("LinkedIn URL", key="pi_linkedin")
                st.text_input("GitHub URL", key="pi_github")

            with st.expander("🎓 Education", expanded=True):
                for i, edu in enumerate(st.session_state.education):
                    with st.container(border=True):
                        # Link widget `key` to the dictionary for this item
                        st.session_state.education[i]['edu_institution_'+str(i)] = st.text_input("Institution", key=f"edu_institution_{edu['id']}")
                        st.session_state.education[i]['edu_degree_'+str(i)] = st.text_input("Degree/Course", key=f"edu_degree_{edu['id']}")
                        st.session_state.education[i]['edu_date_'+str(i)] = st.text_input("Dates", key=f"edu_date_{edu['id']}")
                        st.button("🗑️ Remove", key=f"remove_edu_{edu['id']}", on_click=remove_item, args=('education', i))
                st.button("➕ Add Education", on_click=add_item, args=('education',))

            with st.expander("💼 Experience", expanded=True):
                for i, exp in enumerate(st.session_state.experience):
                    with st.container(border=True):
                        st.session_state.experience[i]['exp_company_'+str(i)] = st.text_input("Company", key=f"exp_company_{exp['id']}")
                        st.session_state.experience[i]['exp_role_'+str(i)] = st.text_input("Role", key=f"exp_role_{exp['id']}")
                        st.session_state.experience[i]['exp_date_'+str(i)] = st.text_input("Dates", key=f"exp_date_{exp['id']}")
                        st.session_state.experience[i]['exp_desc_'+str(i)] = st.text_area("Description (one point per line)", key=f"exp_desc_{exp['id']}")
                        st.button("🗑️ Remove", key=f"remove_exp_{exp['id']}", on_click=remove_item, args=('experience', i))
                st.button("➕ Add Experience", on_click=add_item, args=('experience',))
            
            # (The Projects section would follow the same pattern as Experience)

            with st.expander("🛠️ Skills", expanded=True):
                st.text_area("Technical Skills (e.g., 'Languages: C++, Python')", key="skills_tech", height=150)

        with preview_col:
            st.header("Live Preview")
            
            # Generate the HTML from the current state
            html_resume = generate_html_preview(st.session_state)
            
            # --- Display the live preview ---
            # This is the single, correct location for the preview
            st.markdown(f'<div style="border: 1px solid #ddd; padding: 1rem; height: 80vh; overflow-y: auto;">{html_resume}</div>', unsafe_allow_html=True)

            # --- Download Button ---
            if st.button("📥 Download Resume as PDF", type="primary", use_container_width=True):
                with st.spinner("Generating PDF..."):
                    pdf_path = f"./Generated_Resumes/{st.session_state.get('pi_name', 'resume').replace(' ', '_')}_resume.pdf"
                    os.makedirs("./Generated_Resumes", exist_ok=True)
                    try:
                        # Make sure the path to wkhtmltopdf is correct for your system
                        config = pdfkit.configuration(wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe")
                        pdfkit.from_string(html_resume, pdf_path, configuration=config, options={"enable-local-file-access": ""})
                        
                        with open(pdf_path, "rb") as f:
                            # Use a unique key for the download button to prevent conflicts
                            st.download_button(
                                label="✅ PDF Ready! Click to Download",
                                data=f,
                                file_name=os.path.basename(pdf_path),
                                mime="application/pdf",
                                use_container_width=True,
                                key="download_pdf_button"
                            )
                    except Exception as e:
                        st.error(f"Could not generate PDF: {e}")
                        st.warning("Please ensure 'wkhtmltopdf' is installed and its path is correct.")
            # --- FIXED: MOVED LIVE PREVIEW DISPLAY HERE ---
            # st.markdown(f'<div style="border: 1px solid #ddd; padding: 1rem; height: 80vh; overflow-y: auto;">{html_resume}</div>', unsafe_allow_html=True)
    elif choice == 'Feedback 📝':
        st.title("📝 We value your feedback!")

        name = st.text_input("Your Name")
        email = st.text_input("Your Email")
        overall = st.slider("Overall Experience", 1, 5)
        layout = st.slider("UI Layout & Design", 1, 5)
        usability = st.slider("User-Friendliness", 1, 5)
        analysis = st.slider("Resume Analysis Accuracy", 1, 5)
        generator = st.slider("Resume Generator Quality", 1, 5)
        performance = st.slider("App Speed & Performance", 1, 5)
        feedback = st.text_area("Additional suggestions / thoughts", height=200)

        if st.button("Submit Feedback"):
            if name and email and feedback:
                rating = int((layout + usability + analysis + generator + performance) / 5)
                insert_feedback = """
                    INSERT INTO feedback 
                    (Name, Email, OverallExperience, LayoutRating, UsabilityRating, AnalysisRating, GeneratorRating, PerformanceRating, Rating, Feedback, Timestamp)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute(insert_feedback, (
                    name, email, overall, layout, usability, analysis, generator, performance, rating, feedback, ts
                ))

                
                connection.commit()
                st.success("✅ Thank you! Your detailed feedback has been recorded.")
                st.balloons()
            else:
                st.warning("Please fill in all required fields.")


    #
# ----- This is the COMPLETE Admin Panel Code -----
#
    else:
        ## Secure Admin Side
        st.title("Admin Panel")

        admin_activities = ["Login", "Sign Up"]
        admin_choice = st.sidebar.radio("Admin Actions", admin_activities)

        # --- SIGN UP LOGIC ---
        if admin_choice == "Sign Up":
            st.subheader("Create a New Admin Account")
            new_username = st.text_input("New Username", key="new_admin_user")
            new_password = st.text_input("New Password", type='password', key="new_admin_pass")

            if st.button("Create Account"):
                if new_username and new_password:
                    cursor.execute("SELECT * FROM admin_data WHERE Username = %s", (new_username,))
                    if cursor.fetchone():
                        st.error("Username already exists. Please choose another one.")
                    else:
                        hashed_pw = hash_password(new_password)
                        insert_sql = "INSERT INTO admin_data (Username, PasswordHash) VALUES (%s, %s)"
                        cursor.execute(insert_sql, (new_username, hashed_pw))
                        connection.commit()
                        st.success("Admin account created successfully! Please proceed to Login.")
                else:
                    st.warning("Please enter both a username and password.")

        # --- LOGIN LOGIC ---
        elif admin_choice == "Login":
            st.subheader("Login to Admin Dashboard")

            if 'admin_logged_in' not in st.session_state:
                st.session_state.admin_logged_in = False

            # In the 'Admin' section, inside the login check:
            if st.session_state.admin_logged_in:
                st.success(f"Welcome back, **{st.session_state.admin_username}**!")

                st.subheader("User Submissions")
                user_df = pd.read_sql("SELECT * FROM user_data", connection)
                st.dataframe(user_df)
                st.markdown(get_table_download_link(user_df, 'User_Data.csv', 'Download User Report'), unsafe_allow_html=True)

                # --- ADD THIS BLOCK TO SHOW FEEDBACK ---
                st.subheader("Feedback Submissions")
                feedback_df = pd.read_sql("SELECT * FROM feedback", connection)
                st.dataframe(feedback_df)
                st.markdown(get_table_download_link(feedback_df, 'Feedback_Data.csv', 'Download Feedback Report'), unsafe_allow_html=True)
                # --- END OF ADDITION ---

                if st.button("Logout"):
                    st.session_state.admin_logged_in = False
                    del st.session_state['admin_username']
                    st.rerun()
            
            # If not logged in, show the login form
            else:
                ad_user = st.text_input("Username")
                ad_password = st.text_input("Password", type='password')

                if st.button('Login'):
                    cursor.execute("SELECT PasswordHash FROM admin_data WHERE Username = %s", (ad_user,))
                    result = cursor.fetchone()
                    
                    if result:
                        hashed_pw_from_db = result[0]
                        if verify_password(ad_password, hashed_pw_from_db):
                            st.session_state.admin_logged_in = True
                            st.session_state.admin_username = ad_user
                            st.rerun()
                        else:
                            st.error("Incorrect username or password.")
                    else:
                        st.error("Incorrect username or password.")
                        
                        
run()