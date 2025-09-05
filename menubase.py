# SmartOps-AI: All-in-One Menu Dashboard (Student Edition)
# -------------------------------------------------------
# Streamlit multi-page app with 4 sections:
# - Python Tasks
# - HTML/JS Tasks
# - Linux System via SSH
# - Docker Containers via SSH

import streamlit as st
import tempfile
import boto3

from streamlit_option_menu import option_menu
import os
import paramiko
import pywhatkit as py
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import DuckDuckGoSearchRun

from instagrapi import Client
from twilio.rest import Client as TwilioClient
import pyttsx3
import speech_recognition as sr
import google.generativeai as genai
import tempfile
import subprocess
import google.generativeai as genai
import streamlit as st

# Setup Gemini model (ensure API key is correct)
genai.configure(api_key="")
model = genai.GenerativeModel("models/gemini-1.5-flash")  # or "gemini-pro"
import webbrowser
import time
import requests
from bs4 import BeautifulSoup
from functools import wraps
import threading
from datetime import datetime
import subprocess

st.set_page_config(page_title="Pushpa AI Dashboard", layout="wide")

# ------------------ Sidebar Navigation ------------------
# ------------------ Sidebar Navigation ------------------

# Custom CSS for styling
st.markdown("""
    <style>
    body {
        background-color: #f8f9fa;
    }
    .animated-text {
        font-size: 36px;
        font-weight: bold;
        color: #0072ff;
        text-align: center;
        animation: fadeIn 2s ease-in-out;
    }
    @keyframes fadeIn {
        0% { opacity: 0; transform: translateY(-20px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    .metric-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 20px;
        padding: 20px;
    }
    .metric-card {
        background-color: #ffffff;
        border-radius: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        padding: 25px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        text-align: center;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    .metric-card h2 {
        font-size: 22px;
        color: #007bff;
        margin-bottom: 10px;
    }
    .metric-card p {
        font-size: 16px;
        color: #555;
    }
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center;">
            <img src="data:image/jpeg;base64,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" width="120">
        </div>
        """,
        unsafe_allow_html=True
    )
    selected = option_menu(
        menu_title="🤖 Pushpa Student Console",
        options=[
            "Home",
            "Python Automation Tasks",
            "Web-based HTML/JS Tasks",
            "Linux Command Center (SSH)",
            "Docker Container Manager (SSH)",
            "Windows Automation Suite",
            "Smart File Explorer (AI Powered)",
            "Agents or AI Assistant (Gemini/GPT)",
            "Machine Learning",
            "AWS Cloud Automation",
            "Kubernetes Control Panel",
            "Prompt Engineering Playground🎯",
	    "CV2 Zone"
        ],
        icons=[
            "house-door",
            "code-slash",
            "globe",
            "terminal-fill",
            "box-seam",
            "windows",
            "folder2-open",
            "robot",
            "rocket-takeoff",
            "cloud",
            "diagram-3-fill",
            "lightbulb-fill",
            "robot"
        ],
        default_index=0
    )

# ------------------ Utilities ------------------
def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

logs = []
def log_task(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        logs.append(f"[{datetime.now()}] {func.__name__} called")
        return func(*args, **kwargs)
    return wrapper

# ------------------ Home ------------------
# --- HOME SECTION ---
if selected == "Home":
    st.markdown("<h1 class='animated-text'>Welcome to Pushpa AI Dashboard 🚀</h1>", unsafe_allow_html=True)
    st.markdown("""
        <div class='metric-container'>
            <div class='metric-card'><h2>💻 Python Tasks</h2><p>Automate anything using Python</p></div>
            <div class='metric-card'><h2>🌐 HTML/JS Tasks</h2><p>Web-based smart automations</p></div>
            <div class='metric-card'><h2>🐧 Linux SSH</h2><p>Run Linux commands remotely</p></div>
            <div class='metric-card'><h2>🐳 Docker SSH</h2><p>Manage containers with ease</p></div>
            <div class='metric-card'><h2>🪟 Windows Automation</h2><p>Control your Windows OS</p></div>
            <div class='metric-card'><h2>🗂️ File Explorer (AI)</h2><p>Smart file manager with Gemini</p></div>
            <div class='metric-card'><h2>🤖 Agents/AI Assistant</h2><p>Use Gemini or GPT for automation</p></div>
            <div class='metric-card'><h2>📊 Machine Learning</h2><p>Explore ML tasks and models</p></div>
            <div class='metric-card'><h2>☁️ AWS Cloud</h2><p>Automate AWS EC2 & more</p></div>
            <div class='metric-card'><h2>🧱 K8s Control Panel</h2><p>Manage Kubernetes clusters</p></div>
            <div class='metric-card'><h2>🎯 Prompt Engineering</h2><p>Build powerful AI prompts</p></div>
            <div class='metric-card'><h2>🧠 CV2 Zone</h2><p>Computer Vision & OpenCV tools</p></div>
        </div>
    """, unsafe_allow_html=True)

# ------------------ Python Tasks ------------------
elif selected == "Python Automation Tasks":
    st.header("🐍 Python Automation Tasks")
    task = st.selectbox("Choose a task:", [
    "Send WhatsApp Message", "Send Email", "Post to Instagram",
    "Make a Call", "Ask Gemini AI", "Scrape Website"])

    @log_task
    def whatsapp():
        try:
            import pywhatkit as py
            mob = st.text_input("Enter mobile number:")
            msg = st.text_input("Enter message:")
            hour = st.number_input("Hour (24h format):", 0, 23, value=datetime.now().hour)
            minute = st.number_input("Minute:", 0, 59, value=(datetime.now().minute + 2) % 60)
            if st.button("Send WhatsApp"):
                py.sendwhatmsg(mob, msg, int(hour), int(minute))
                st.success("✅ WhatsApp Message Scheduled")
        except Exception as e:
            st.error(f"❌ Error: {e}")

    @log_task
   
    def email_send():
     st.subheader("📧 Send Email")

     sender_email = "23tec2cs491@vgu.ac.in"
     app_password = ""  # App-specific password
     receiver_email = st.text_input("Receiver's Email")
     subject = st.text_input("Subject")
     message = st.text_area("Message")

     if st.button("Send Email"):
        if not receiver_email or not subject or not message:
            st.warning("⚠️ Please fill all fields before sending.")
        else:
            try:
                py.send_mail(
                    sender_email,
                    app_password,
                    subject,
                    message,
                    receiver_email
                )
                st.success("✅ Email sent successfully!")
            except Exception as e:
                st.error(f"❌ Failed to send email: {e}")
    
    @log_task
   
    def insta():
     st.subheader("📸 Instagram Photo Uploader")

     username = st.text_input("Instagram Username")
     password = st.text_input("Instagram Password", type="password")
     path = st.text_input("Enter full path to image (.jpg/.png)")
     caption = st.text_area("Caption")

     if st.button("Post to Instagram"):
        if not (username and password and path and caption):
            st.warning("⚠️ Please fill in all fields.")
            return

        if not os.path.isfile(path):
            st.error("❌ File not found. Please check the image path.")
            return

        try:
            cs = Client()
            cs.login(username, password)
            st.info("🔐 Logged in successfully... Posting image...")

            result = cs.photo_upload(path, caption)

            if result:
                st.success("✅ Instagram Post Uploaded Successfully!")
            else:
                st.error("❌ Upload failed. Please check your credentials or try again.")

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
               
     
    @log_task
    def call():
     from twilio.rest import Client
     account_sid = ""
     auth_token = ""
     from_number = ""  # Your Twilio number
     to_number = st.text_input("Enter receiver's phone number (e.g. +91xxxxxxxxxx):")

     if st.button("Make Call"):
        if to_number:
            try:
                client = Client(account_sid, auth_token)
                call = client.calls.create(
                    twiml='<Response><Say>Hi! This is a test call from SmartOps AI assistant.</Say></Response>',
                    to=to_number,
                    from_=from_number
                )
                st.success("✅ Call initiated successfully!")
            except Exception as e:
                st.error(f"❌ Error making call: {e}")
        else:
            st.warning("Please enter a valid phone number.")  
    @log_task
    def gemini():
        prompt = st.text_area("Ask Gemini anything")
        if st.button("Ask Gemini"):
            try:
                import google.generativeai as genai
                genai.configure(api_key="")
                model = genai.GenerativeModel("models/gemini-1.5-flash")
                response = model.generate_content(prompt)
                st.code(response.text, language="markdown")
            except Exception as e:
                st.error(f"❌ Gemini Error: {e}")

    @log_task
    def scrape():
        url = st.text_input("Website URL")
        tag = st.text_input("HTML Tag (e.g., h1, p)")
        if st.button("Scrape Content"):
            try:
                import requests
                from bs4 import BeautifulSoup
                res = requests.get(url)
                soup = BeautifulSoup(res.text, "html.parser")
                results = soup.find_all(tag)
                for t in results:
                    st.write(t.text)
            except Exception as e:
                st.error(f"Error: {e}")

    if task == "Send WhatsApp Message": whatsapp()
    elif task == "Send Email": email_send()
    elif task == "Post to Instagram": insta()
    elif task == "Make a Call": call()
    elif task == "Ask Gemini AI": gemini()
    elif task == "Scrape Website": scrape()

    with st.expander("📜 Show Logs"):
        st.code("\n".join(logs))
    if st.button("💾 Export Logs to TXT"):
        with open("smartops_logs.txt", "w") as f:
            f.write("\n".join(logs))
        st.success("Logs saved to smartops_logs.txt")
# ------------------ HTML/JS Tasks ------------------
elif selected == "Web-based HTML/JS Tasks":
    st.header("🌐 HTML/JS Integration")
    st.markdown("Launch your browser-based utilities.")
    
    html_options = {
        "Calculate Age": "calculate_Age.html",
        "Calculate BMI": "calculate_BMI.html",
        "Open Camera": "camera2.html",
        "Capture and Email": "capture_and_email.html",
        "Dark Mode Switch": "darkmode.html",
        "Goal Countdown": "goalcountdown.html",
        "GPS Location": "gps.html",
        "Nearby Grocery Store": "grocery_store_near_me.html",
        "Gmail Info": "info_of_your_lastgmail.html",
        "Internet Speed": "internet_speed.html",
        "Live Clock": "liveclock.html",
        "Mood Music": "moodmusic.html",
        "Send WhatsApp Message": "send_whatsmsg.html",
        "Simple Calculator": "simple_calculator.html",
        "Simple Web Template": "simple_web_html.html",
        "Speak My Text": "speak_my_text.html",
        "Speed Tester": "speedtester.html",
        "Temperature Converter": "temperature_converter.html",
        "Send Email": "to_send_email.html",
        "Unit Converter": "unitconverter.html",
        "Video & Capture": "video_and_capture.html"
    }

    choice = st.selectbox("Choose task to open:", list(html_options.keys()))
    if st.button("Launch HTML Task"):
        file_path = os.path.abspath(f"C:/Users/Mahak/Documents/git2/{html_options[choice]}")
        webbrowser.open(f"file://{file_path}")
        st.success(f"🚀 Launched {choice}")

# ------------------ Linux Menu ------------------
elif selected == "Linux Command Center (SSH)":
    st.header("🐧 Linux Remote Terminal + AI")
    host = st.text_input("Remote Host")
    user = st.text_input("Username")
    password = st.text_input("Password", type="password")
    cmd = st.text_area("Enter Linux command")
    if st.button("Run Command via SSH"):
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(hostname=host, username=user, password=password)
            stdin, stdout, stderr = ssh.exec_command(cmd)
            st.text("Output:")
            st.code(stdout.read().decode())
            st.text("Errors:")
            st.code(stderr.read().decode())
            ssh.close()
        except Exception as e:
            st.error(str(e))

    st.markdown("### 📘 Suggested Commands")
    if st.button("Show 50+ Basic Linux Commands"):
        with st.expander("📗 Commands"):
            st.code("""
ls -l
cd /home
pwd
mkdir test
touch file.txt
rm file.txt
cp file1 file2
mv file1 file2
cat file.txt
nano file.txt
vim file.txt
chmod +x file.sh
chown user:user file.txt
ps aux
top
htop
kill -9 PID
ifconfig
ip a
df -h
du -sh
mount
dumpe2fs
fdisk -l
mkfs.ext4 /dev/sdb1
parted /dev/sdb
lsblk
blkid
useradd test
passwd test
usermod -aG sudo test
userdel test
groupadd dev
groupdel dev
ping google.com
traceroute google.com
netstat -tulnp
ss -tuln
ufw enable
ufw allow 22
ufw status
journalctl
systemctl status sshd
systemctl start nginx
systemctl enable docker
crontab -e
echo "Hello"
exit
reboot
shutdown now
            """, language="bash")

    st.markdown("### 🤖 Ask Gemini to Explain Linux Commands")
    command = st.text_input("🔧 Enter Linux command to understand")
    if st.button("💬 Ask Gemini to Explain"):
        try:
            genai.configure(api_key="")
            model = genai.GenerativeModel("models/gemini-1.5-flash")
            query = f"Explain the command: `{command}`. What does it do? How and when is it used?"
            response = model.generate_content(query)
            if hasattr(response, 'text'):
                st.markdown("### 🤖 Gemini's Explanation:")
                st.write(response.text)
            else:
                st.warning("⚠️ No response from Gemini.")
        except Exception as e:
            st.error(f"Gemini Error: {e}")


# ------------------ Docker Menu ------------------
# ------------------ Docker Menu ------------------
elif selected == "Docker Container Manager (SSH)":
    st.header("🐳 Docker via SSH (Remote Execution)")
    host = st.text_input("Remote Host (e.g., 192.168.1.100)", key="docker_host")
    user = st.text_input("Username", key="docker_user")
    password = st.text_input("Password", type="password", key="docker_pass")
    docker_command = st.text_area("Enter Docker command (e.g., docker ps -a)", key="docker_cmd")

    if st.button("Run Docker Command via SSH"):
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(hostname=host, username=user, password=password)
            stdin, stdout, stderr = ssh.exec_command(docker_command)
            output = stdout.read().decode()
            errors = stderr.read().decode()

            if output:
                st.code(output)
            if errors:
                st.error(errors)
            ssh.close()
        except Exception as e:
            st.error(f"SSH Connection Failed: {e}")

    st.markdown("### 🧩 Common Docker Commands with Descriptions")
    docker_tasks = {
        "📦 Show All Containers": "docker ps -a",
        "📂 Show All Images": "docker images",
        "🚀 Run Ubuntu Container": "docker run -it ubuntu bash",
        "🔍 Inspect a Container": "docker inspect <container_id>",
        "🛑 Stop a Container": "docker stop <container_id>",
        "❌ Remove a Container": "docker rm <container_id>",
        "🧹 Remove an Image": "docker rmi <image_id>",
        "🔄 Restart a Container": "docker restart <container_id>",
        "📡 Show Running Containers": "docker ps",
        "🐳 Enter Container Shell": "docker exec -it <container_id> bash",
        "🧱 Build Image from Dockerfile": "docker build -t myapp .",
        "🌐 Show Docker Networks": "docker network ls",
        "💾 Show Docker Volumes": "docker volume ls"
    }

    selected_task = st.selectbox("Choose a Docker Operation", list(docker_tasks.keys()))
    if selected_task:
        st.code(docker_tasks[selected_task], language="bash")

    # ---------------- Gemini for Docker ----------------
    st.subheader("🐳 Ask Gemini to Explain Docker Command")
    docker_input = st.text_input("🐳 Enter Docker command to explain", key="docker_input_text")

    if "show_docker_explanation" not in st.session_state:
        st.session_state["show_docker_explanation"] = False

    if st.button("💬 Explain with Gemini"):
        if docker_input.strip() == "":
            st.warning("Please enter a Docker command first.")
        else:
            st.session_state["show_docker_explanation"] = True

    if st.session_state["show_docker_explanation"]:
        try:
            genai.configure(api_key="")
            model = genai.GenerativeModel("models/gemini-1.5-flash")
            prompt = f"Explain the Docker command: `{docker_input}` in simple language with usage examples."
            response = model.generate_content(prompt, stream=False)
            content = getattr(response, "text", str(response))
            st.markdown("### 📘 Gemini's Explanation:")
            st.write(content)
        except Exception as e:
            st.error(f"❌ Gemini Error: {e}")
# ------------------ Machine Learning Section ------------------
elif selected == "Machine Learning":
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    from sklearn.model_selection import train_test_split
    from sklearn.linear_model import LinearRegression
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_squared_error, r2_score

    st.header("🤖 Machine Learning Playground")

    # Upload CSV
    uploaded_file = st.file_uploader("📂 Upload your CSV dataset", type=["csv"])
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
        st.success("✅ File Uploaded Successfully")
        st.dataframe(data.head())

        with st.form("ml_form"):
            st.subheader("🔍 Select Features & Target")
            all_columns = list(data.columns)
            target = st.selectbox("🎯 Select Target Column", all_columns)
            features = st.multiselect("📊 Select Feature Columns", [col for col in all_columns if col != target])
            model_type = st.selectbox("🤖 Choose Model", ["Linear Regression", "Random Forest"])
            submit = st.form_submit_button("🚀 Train Model")

        if submit:
            if len(features) == 0:
                st.error("Please select at least one feature column.")
            else:
                try:
                    # Clean and prepare data
                    data = data.dropna()
                    X = data[features].select_dtypes(include=['number'])
                    y = data[target]
                    y = y.loc[X.index]

                    # Train-test split
                    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

                    # Choose model
                    model = LinearRegression() if model_type == "Linear Regression" else RandomForestRegressor()

                    # Train model
                    model.fit(X_train, y_train)
                    predictions = model.predict(X_test)

                    # Results
                    st.success("✅ Model Trained Successfully!")
                    st.markdown(f"*R² Score:* {r2_score(y_test, predictions):.4f}")
                    st.markdown(f"*MSE:* {mean_squared_error(y_test, predictions):.4f}")

                    # Plot predictions vs actual
                    fig, ax = plt.subplots()
                    sns.scatterplot(x=y_test, y=predictions, ax=ax)
                    ax.set_xlabel("Actual")
                    ax.set_ylabel("Predicted")
                    ax.set_title("📈 Actual vs Predicted")
                    st.pyplot(fig)

                    # Feature importances (only for Random Forest)
                    if model_type == "Random Forest":
                        importances = model.feature_importances_
                        fig2, ax2 = plt.subplots()
                        sns.barplot(x=importances, y=X.columns, ax=ax2)
                        ax2.set_title("📌 Feature Importance")
                        st.pyplot(fig2)

                    # Predict new data
                    st.subheader("🔮 Predict on New Data")
                    new_input = []
                    for feat in X.columns:
                        val = st.number_input(f"Enter value for {feat}", value=float(data[feat].mean()))
                        new_input.append(val)
                    if st.button("🔍 Predict Now"):
                        result = model.predict([new_input])
                        st.success(f"🎯 Predicted {target}: {result[0]:.4f}")

                except Exception as e:
                    st.error(f"⚠️ Error during training: {e}")
# ------------------ Windows Tasks ------------------
elif selected == "Windows Automation Suite":
    st.header("🪟 Windows Automation Tasks")

    windows_task = st.selectbox("Choose a Windows Task:", [
        "Drop Down Menu","Open Notepad", "Open Calculator", "Open Command Prompt", "Open File Explorer",
        "Open Chrome", "Open MS Word", "Open MS Excel", "Open Specific Folder",
        "Play Music Folder", "Shutdown", "Restart", "Lock Screen"
    ])

    if windows_task == "":
        st.success("")
      
    elif windows_task == "Open Notepad":
        st.success("Opening Notepad...")
        os.system("notepad")

    elif windows_task == "Open Calculator":
        st.success("Opening Calculator...")
        os.system("calc")

    elif windows_task == "Open Command Prompt":
        st.success("Opening CMD...")
        os.system("start cmd")

    elif windows_task == "Open File Explorer":
        st.success("Opening Explorer...")
        os.system("explorer")

    elif windows_task == "Open Chrome":
        st.success("Opening Chrome Browser...")
        os.system("start chrome")

    elif windows_task == "Open MS Word":
        st.success("Opening Microsoft Word...")
        os.system("start winword")

    elif windows_task == "Open MS Excel":
        st.success("Opening Microsoft Excel...")
        os.system("start excel")

    elif windows_task == "Open Specific Folder":
        folder_path = st.text_input("Enter full folder path:")
        if st.button("Open Folder"):
            if os.path.exists(folder_path):
                os.startfile(folder_path)
                st.success("📂 Folder opened.")
            else:
                st.error("❌ Path not found.")

    elif windows_task == "Play Music Folder":
        music_dir = "C:\\Users\\Public\\Music"  # Customize this path
        try:
            os.startfile(music_dir)
            st.success("🎵 Music folder opened.")
        except:
            st.error("❌ Unable to open music folder.")

    elif windows_task == "Shutdown":
        st.warning("System will shutdown in 5 seconds.")
        os.system("shutdown /s /t 5")

    elif windows_task == "Restart":
        st.warning("System will restart in 5 seconds.")
        os.system("shutdown /r /t 5")

    elif windows_task == "Lock Screen":
        st.info("Locking the system.")
        os.system("rundll32.exe user32.dll,LockWorkStation")
elif selected == "Smart File Explorer (AI Powered)":
    import shutil
    import datetime
    from google.generativeai import configure, GenerativeModel

    st.title("📁 SmartFile AI - Intelligent File Manager")

    # ✅ Gemini setup (only once in app)
    configure(api_key="")
    model = GenerativeModel("gemini-1.5-flash")

    # ✅ Utility Functions
    def list_files(directory):
        try:
            entries = []
            for file in os.listdir(directory):
                path = os.path.join(directory, file)
                size = os.path.getsize(path)
                modified = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M:%S')
                file_type = "Folder" if os.path.isdir(path) else "File"
                entries.append({
                    "Name": file,
                    "Size (KB)": round(size / 1024, 2),
                    "Type": file_type,
                    "Modified": modified
                })
            return entries
        except Exception as e:
            return f"Error: {e}"

    def rename_file(directory, old_name, new_name):
        try:
            os.rename(os.path.join(directory, old_name), os.path.join(directory, new_name))
            return "✅ Renamed successfully."
        except Exception as e:
            return f"❌ Error: {e}"

    def delete_path(directory, name):
        try:
            full_path = os.path.join(directory, name)
            if os.path.isfile(full_path):
                os.remove(full_path)
            elif os.path.isdir(full_path):
                shutil.rmtree(full_path)
            else:
                return "⚠️ Invalid file or folder name."
            return "🗑️ Deleted successfully."
        except Exception as e:
            return f"❌ Error: {e}"

    def create_dir(directory, folder_name):
        try:
            os.makedirs(os.path.join(directory, folder_name), exist_ok=True)
            return "📁 Directory created successfully."
        except Exception as e:
            return f"❌ Error: {e}"

    def interpret_query(query, file_info_list):
        file_names = [item["Name"] for item in file_info_list]
        prompt = f"""
        Given this list of files and folders:
        {file_names}
        Respond to this query: "{query}"
        Return only relevant file/folder names.
        """
        response = model.generate_content(prompt)
        return response.text

    # ✅ Input
    directory = st.text_input("📂 Enter the directory path you want to manage")

    st.sidebar.header("⚙️ Choose an Action")
    action = st.sidebar.radio("Select Operation", [
        "List Files", "Rename File", "Delete File/Folder", 
        "Create Directory", "AI File Search", "Folder Summary"
    ])

    if directory:
        if action == "List Files":
            result = list_files(directory)
            if isinstance(result, list):
                sort_by = st.selectbox("Sort by", ["Name", "Size (KB)", "Type", "Modified"])
                sort_order = st.radio("Order", ["Ascending", "Descending"], horizontal=True)
                result.sort(key=lambda x: x[sort_by], reverse=(sort_order == "Descending"))
                st.dataframe(result)
            else:
                st.error(result)

        elif action == "Rename File":
            old_name = st.text_input("🔤 Old file/folder name")
            new_name = st.text_input("🆕 New name")
            if st.button("Rename"):
                st.success(rename_file(directory, old_name, new_name))

        elif action == "Delete File/Folder":
            name = st.text_input("🗑️ Enter name to delete")
            if st.button("Delete"):
                st.warning(delete_path(directory, name))

        elif action == "Create Directory":
            folder_name = st.text_input("📂 New folder name")
            if st.button("Create"):
                st.success(create_dir(directory, folder_name))

        elif action == "AI File Search":
            query = st.text_input("💬 Ask about files (e.g., 'Show all PDFs')")
            files = list_files(directory)
            if st.button("Search") and isinstance(files, list):
                response = interpret_query(query, files)
                st.info(response)

        elif action == "Folder Summary":
            files = list_files(directory)
            if st.button("Summarize") and isinstance(files, list):
                summary_prompt = f"Summarize the contents of the following files and folders:\n{[f['Name'] for f in files]}"
                response = model.generate_content(summary_prompt)
                st.write(response.text)
    else:
        st.info("👆 Enter a valid directory path to begin.")
# ------------------- AGENTIC AI SECTION -------------------

# ------------------- AGENTIC AI SECTION -------------------
elif selected == "Agents or AI Assistant (Gemini/GPT)":
 st.header("🪟 MY AGENTS")
 agent = st.selectbox("Select Agent", [
    "Text Reader Agent", 
    "PDF Summarizer Agent", 
    "Image Describer Agent", 
    "WordPress Editor Agent", 
    "Auto WhatsApp Bot Agent",
    "Auto Email Agent",
    "YouTube Song Player Agent",          
    "Google Search Agent",                
    "AI Calculator Agent",
    "Agentic AI Search Agent"             # ✅ NEW
 ])

# ---------------- TEXT READER AGENT ----------------
 if agent == "Text Reader Agent":
    file = st.file_uploader("📄 Upload Text File", type=["txt"])
    if file:
        text = file.read().decode("utf-8")
        st.subheader("📜 File Content:")
        st.text(text)

# ---------------- AGENTIC AI SEARCH AGENT ----------------
 elif agent == "Agentic AI Search Agent":
    st.subheader("🔍 Ask Anything with Agentic AI (Gemini + DuckDuckGo)")

    from langgraph.prebuilt import create_react_agent
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain.tools import DuckDuckGoSearchRun

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key="",  # 🔑 Replace with your Gemini API key
        convert_system_message_to_human=True,
        temperature=0.7,
    )

    search_tool = DuckDuckGoSearchRun()
    tools = [search_tool]

    agent_ai = create_react_agent(llm, tools)

    user_query = st.text_input("🧠 Ask me anything...")

    if user_query:
        with st.spinner("🤖 Gemini is thinking..."):
            input_message = {"role": "user", "content": user_query}
            full_response = ""

            for step in agent_ai.stream({"messages": [input_message]}, stream_mode="values"):
                latest = step["messages"][-1].content
                full_response += latest
                st.markdown(f"📝 **AI Response:** {latest}")

        st.success("✅ Done with Agentic AI!")

# ---------------- PDF SUMMARIZER AGENT ----------------
 elif agent == "PDF Summarizer Agent":
    pdf = st.file_uploader("📄 Upload PDF File", type=["pdf"])
    if pdf:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(pdf.read())
            tmp_path = tmp.name
        try:
            result = subprocess.getoutput(f"pdftotext {tmp_path} -")
            if result.strip() == "":
                st.error("❌ Could not extract text. Make sure the PDF has selectable text.")
            else:
                summary = model.generate_content(f"Summarize this PDF content:\n\n{result}").text
                st.subheader("📘 PDF Summary:")
                st.write(summary)
        except Exception as e:
            st.error(f"❌ Error: {e}")

# ---------------- IMAGE DESCRIBER AGENT ----------------
 elif agent == "Image Describer Agent":
    img = st.file_uploader("🖼️ Upload Image", type=["png", "jpg", "jpeg"])
    if img:
        st.image(img, caption="Uploaded Image", use_column_width=True)
        img_bytes = img.read()
        try:
            response = model.generate_content(["Describe this image briefly:", img_bytes])
            st.subheader("📝 Image Description:")
            st.write(response.text)
        except Exception as e:
            st.error(f"❌ Error: {e}")

# ---------------- WORDPRESS EDITOR AGENT ----------------
 elif agent == "WordPress Editor Agent":
    st.warning("🚧 WordPress API integration coming soon! Stay tuned.")

# ---------------- YOUTUBE SONG PLAYER AGENT ----------------
 elif agent == "YouTube Song Player Agent":
    st.subheader("🎵 Play Song on YouTube")
    song = st.text_input("Enter song name")
    if st.button("▶️ Play"):
        if song:
            import webbrowser
            search_url = f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"
            webbrowser.open(search_url)
            st.success(f"Opened YouTube for: {song}")
        else:
            st.warning("Please enter a song name!")

# ---------------- GOOGLE SEARCH AGENT ----------------
 elif agent == "Google Search Agent":
    st.subheader("🔍 Search Anything on Google")
    query = st.text_input("Enter search query")
    if st.button("🔎 Search"):
        if query:
            import webbrowser
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            st.success(f"Searching Google for: {query}")
        else:
            st.warning("Please enter a search term!")
# ---------------- AI CALCULATOR AGENT ----------------
 elif agent == "AI Calculator Agent":
    st.subheader("🧮 Ask AI to Calculate Anything")
    expression = st.text_input("Enter mathematical expression or question")
    if st.button("🧠 Calculate"):
        if expression:
            try:
                response = model.generate_content(f"Calculate or answer this: {expression}")
                st.success("✅ Answer:")
                st.write(response.text)
            except Exception as e:
                st.error("❌ Failed to calculate:")
                st.error(str(e))
        else:
            st.warning("Please enter a valid question or formula!")

# ---------------- AUTO WHATSAPP BOT AGENT ----------------
 elif agent == "Auto WhatsApp Bot Agent":
    st.subheader("💬 Send WhatsApp Message using AI Bot")
    number = st.text_input("Enter WhatsApp Number with Country Code (e.g. +919876543210)")
    msg = st.text_area("Enter Message to Send")

    hour = st.number_input("Hour (24-hr format)", min_value=0, max_value=23, value=12)
    minute = st.number_input("Minute", min_value=0, max_value=59, value=30)

    if st.button("📤 Send WhatsApp Message"):
        try:
            import pywhatkit
            pywhatkit.sendwhatmsg(number, msg, hour, minute)
            st.success("✅ Message scheduled! WhatsApp Web will open automatically.")
        except Exception as e:
            st.error(f"❌ Failed to send message: {e}")

# ---------------- AUTO EMAIL AGENT ----------------
 elif agent == "Auto Email Agent":
    st.subheader("📧 Send Email using AI Bot")

    # ✅ Predefined sender credentials (Use environment variables in production)
    sender_email = "harshkumar55harsh@gmail.com"
    sender_pass = ""

    receiver_email = st.text_input("Receiver's Email")
    subject = st.text_input("Email Subject")
    content = st.text_area("Email Body")

    if st.button("📤 Send Email"):
        try:
            import pywhatkit
            pywhatkit.send_mail(
                sender_email,
                sender_pass,
                subject,
                content,
                receiver_email
            )
            st.success("✅ Email sent successfully!")
        except Exception as e:
            st.error(f"❌ Failed to send email: {e}")
# ------------------ Kubernetes Tasks ------------------
elif selected == "Kubernetes Control Panel":
    st.header("☸️ Kubernetes Control Panel")
    st.markdown("Perform Kubernetes operations using Minikube")

    task = st.selectbox("Select Kubernetes Task", [
        "Start Minikube",
        "Check Minikube Status",
        "Get Kubernetes Version",
        "Get Nodes",
        "Get Pods",
        "Get Services",
        "Custom kubectl Command"
    ])

    @log_task
    def run_k8s_command(cmd):
        try:
            with st.spinner(f"Running: {cmd}"):
                output = subprocess.getoutput(cmd)
                st.code(output)
        except Exception as e:
            st.error(f"❌ Error: {e}")

    if task == "Start Minikube":
        if st.button("🚀 Start Minikube"):
            run_k8s_command("minikube start")

    elif task == "Check Minikube Status":
        if st.button("📊 Check Status"):
            run_k8s_command("minikube status")

    elif task == "Get Kubernetes Version":
        if st.button("📦 Get Version"):
            run_k8s_command("kubectl version --client")

    elif task == "Get Nodes":
        if st.button("🧱 Get Nodes"):
            run_k8s_command("kubectl get nodes")

    elif task == "Get Pods":
        namespace = st.text_input("Namespace (leave blank for default)", "")
        cmd = "kubectl get pods"
        if namespace:
            cmd += f" -n {namespace}"
        if st.button("📦 Get Pods"):
            run_k8s_command(cmd)

    elif task == "Get Services":
        if st.button("🛰️ Get Services"):
            run_k8s_command("kubectl get services")

    elif task == "Custom kubectl Command":
        custom_cmd = st.text_input("Enter kubectl command (without 'kubectl'):")
        if st.button("🛠️ Run Custom Command"):
            run_k8s_command(f"kubectl {custom_cmd}")

# ---------------- AWS EC2 SECTION ----------------
elif selected == "AWS Cloud Automation":
    import boto3

    st.title("🚀 AWS EC2 Automation Dashboard")
    st.markdown("Easily launch or terminate AWS EC2 instances (Free Tier eligible).")

    region = st.selectbox("🌍 Select AWS Region", [
        "ap-south-1",      # Mumbai
        "us-east-1",       # N. Virginia
        "us-west-1",       # N. California
        "ap-southeast-1"   # Singapore
    ])

    # ✅ Free Tier Eligible AMI for each region
    ami_map = {
        "ap-south-1": "ami-03bb6d83c60fc5f7c",     # Amazon Linux 2 (Mumbai)
        "us-east-1": "ami-0c2b8ca1dad447f8a",      # Amazon Linux 2 (N. Virginia)
        "us-west-1": "ami-0b2f6494ff0b07a0e",      # Amazon Linux 2 (N. California)
        "ap-southeast-1": "ami-0233214e13e500f77"  # Amazon Linux 2 (Singapore)
    }

    try:
        myec2 = boto3.client("ec2", region_name=region)
    except Exception as e:
        st.error(f"❌ Boto3 client error: {e}")
        st.stop()

    action = st.radio("⚙️ Select Action", ["Launch Instance", "Terminate Instance"])

    if action == "Launch Instance":
        name = st.text_input("📛 Enter EC2 Instance Name")
        key_required = st.radio("🔐 Generate New Key Pair?", ["Yes", "No"])

        if st.button("🚀 Launch EC2 Instance"):
            key_name = None

            if key_required == "Yes":
                key_name = f"{name}-key"
                try:
                    key_pair = myec2.create_key_pair(KeyName=key_name)
                    st.success(f"✅ Key Pair `{key_name}` created.")
                except Exception as e:
                    st.warning(f"⚠️ Could not create key: {e}")
                    st.stop()
            else:
                key_name = st.text_input("Enter your existing key pair name")
                if not key_name:
                    st.warning("❗ Please provide your key name.")
                    st.stop()

            try:
                response = myec2.run_instances(
                    ImageId=ami_map[region],
                    InstanceType="t2.micro",
                    KeyName=key_name,
                    MaxCount=1,
                    MinCount=1,
                    TagSpecifications=[{
                        'ResourceType': 'instance',
                        'Tags': [{'Key': 'Name', 'Value': name}]
                    }]
                )
                instance_id = response['Instances'][0]['InstanceId']
                st.success(f"✅ Free Tier Instance `{name}` launched successfully! 🚀 Instance ID: `{instance_id}`")
            except Exception as e:
                st.error(f"❌ Failed to launch instance: {e}")
# ---------------- Prompt Playground Section ----------------
elif selected == "Prompt Engineering Playground🎯":
    st.title("🎯 Prompt Engineering Playground")
    st.markdown("Try out your best prompts or select from common prompt templates below.")

    # Model Selector
    model_choice = st.radio("🤖 Choose Model:", ["Gemini 1.5", "GPT-4.5"])

    # Prompt Templates
    st.subheader("📚 Choose a prompt template")
    prompt_options = {
        "✍️ Resume Builder": "Create a professional resume for a Computer Science student with skills in Python, Machine Learning, and Web Development.",
        "📧 Email Generator": "Write a formal email to your professor requesting an extension for the assignment deadline due to medical issues.",
        "🧠 Code Explainer": "Explain this Python code in simple terms: def fibonacci(n): return 1 if n <= 2 else fibonacci(n-1) + fibonacci(n-2)",
        "💼 Startup Idea Generator": "Give me 3 unique startup ideas for solving mental health problems using AI.",
        "📣 Marketing Copy Writer": "Write a catchy product description for a smartwatch that tracks stress, heart rate, and sleep quality.",
        "🗣️ Interview Q&A Generator": "Generate 5 interview questions and model answers for a web developer role.",
    }

    selected_prompt_title = st.selectbox("🎯 Select a predefined prompt", list(prompt_options.keys()))
    user_prompt = st.text_area("🧠 Or write your own prompt:", value=prompt_options[selected_prompt_title], height=200)

    temperature = st.slider("🎛️ Creativity Level (temperature)", 0.0, 1.0, 0.7)

    if st.button("🔍 Run Prompt"):
        with st.spinner("Thinking..."):
            try:
                if model_choice == "Gemini 1.5":
                    import google.generativeai as genai
                    # ✅ Secure way (recommended):
                    # genai.configure(api_key=st.secrets["gemini"]["api_key"])
                    
                    # 🔓 Unsafe for demo (but works)
                    genai.configure(api_key="")

                    model = genai.GenerativeModel("gemini-1.5-flash")
                    response = model.generate_content(user_prompt)
                    result_text = response.text

                    st.success("✅ Response from Gemini:")
                    st.markdown("### 📤 Prompt Used:")
                    st.code(user_prompt, language='markdown')
                    st.markdown("### 🤖 AI Response:")
                    st.markdown(result_text)

                elif model_choice == "GPT-4.5":
                    import openai
                    openai.api_key = st.secrets["openai_api_key"]  # ✅ Store safely in .streamlit/secrets.toml

                    response = openai.ChatCompletion.create(
                        model="gpt-4",
                        messages=[{"role": "user", "content": user_prompt}],
                        temperature=temperature
                    )
                    result_text = response.choices[0].message.content

                    st.success("✅ Response from GPT-4:")
                    st.markdown("### 📤 Prompt Used:")
                    st.code(user_prompt, language='markdown')
                    st.markdown("### 🤖 AI Response:")
                    st.markdown(result_text)

            except Exception as e:
                st.error(f"❌ Error: {e}")
# ---------------------- CV2 ZONE PROJECTS ----------------------
elif selected == "CV2 Zone":

    import streamlit as st
    import cv2
    import numpy as np
    from cvzone.HandTrackingModule import HandDetector
    from cvzone.FaceDetectionModule import FaceDetector
    import imutils

    st.title("🧠 CV2 Zone - Hands & Faces")
    project = st.selectbox("📂 Select a Project", ["Hand-Controlled EC2 Launcher", "Virtual Bank Assistant"])

    # ---------------------- HAND EC2 LAUNCHER ----------------------
    if project == "Hand-Controlled EC2 Launcher":
        st.info("🖐️ Launch or Terminate AWS EC2 Instances using Hand Gestures")
        st.markdown("""
        ### ✋ Gesture Guide:
        - **Left Hand + 1-5 Fingers:** Launch EC2 (each finger = 1 instance)
        - **Right Hand + 5 Fingers:** Terminate all running EC2 instances
        - Press **'q'** to exit
        """)

        run = st.checkbox("▶️ Start EC2 Control")
        if run:
            cap = cv2.VideoCapture(0)
            detector = HandDetector(detectionCon=0.8, maxHands=2)
            ec2 = boto3.resource("ec2")

            while True:
                success, img = cap.read()
                hands, img = detector.findHands(img)
                if hands:
                    hand1 = hands[0]
                    fingers1 = detector.fingersUp(hand1)
                    count = fingers1.count(1)
                    handType1 = hand1["type"]

                    if handType1 == "Left" and count > 0:
                        ec2.create_instances(
                            InstanceType="t2.micro",
                            ImageId="ami-0a3ece531caa5d49d",
                            MinCount=1,
                            MaxCount=count
                        )
                        print(f"✅ Launched {count} EC2 instance(s)")

                    if handType1 == "Right" and count == 5:
                        instances = ec2.instances.filter(Filters=[{
                            'Name': 'instance-state-name',
                            'Values': ['running']
                        }])
                        for i in instances:
                            i.terminate()
                            print(f"🛑 Terminated instance: {i.id}")

                cv2.imshow("EC2 Control", img)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            cap.release()
            cv2.destroyAllWindows()

    # ---------------------- VIRTUAL BANK ASSISTANT ----------------------
    elif project == "Virtual Bank Assistant":
        st.info("🏦 Talk to your bank using hand gestures and hear audio responses")
        st.markdown("""
        ### ✋ Gesture Guide:
        | 🖐️ Fingers Up | 📋 Action                              |
        |---------------|----------------------------------------|
        | 1             | Speak balance info (from balance.txt)  |
        | 2             | Speak recent statement (statement.txt) |
        | 3             | Speak loan details (loan_info.pdf)     |
        | 4             | Speak support info (support_note.txt) |
        | ✌️ 2 Fingers (Index + Middle) | Take screenshot         |
        | 5             | Exit assistant                         |
        """)

        def speak(text):
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()

        run = st.checkbox("▶️ Start Bank Assistant")
        if run:
            cap = cv2.VideoCapture(0)
            detector = HandDetector(detectionCon=0.8, maxHands=1)

            while True:
                success, img = cap.read()
                hands, img = detector.findHands(img)
                if hands:
                    hand = hands[0]
                    fingers = detector.fingersUp(hand)
                    total = fingers.count(1)

                    if total == 1:
                        with open("bank_data/balance.txt") as f:
                            speak(f.read())

                    elif total == 2 and fingers[0] == 1 and fingers[1] == 1:
                        timestamp = time.strftime("%Y%m%d-%H%M%S")
                        cv2.imwrite(f"screenshot_{timestamp}.png", img)
                        speak("📸 Screenshot taken")

                    elif total == 2:
                        with open("bank_data/statement.txt") as f:
                            speak(f.read())

                    elif total == 3:
                        with open("bank_data/loan_info.pdf", 'rb') as f:
                            reader = PyPDF2.PdfReader(f)
                            text = ''
                            for page in reader.pages:
                                text += page.extract_text()
                            speak(text)

                    elif total == 4:
                        with open("bank_data/support_note.txt") as f:
                            speak(f.read())

                    elif total == 5:
                        speak("👋 Exiting Virtual Bank Assistant")
                        break

                cv2.imshow("Bank Assistant", img)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()

    st.markdown("---")
    st.caption("🚀 Built by Pushpendra Regar ")
