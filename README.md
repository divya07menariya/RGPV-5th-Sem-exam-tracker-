# 🎓 RGPV B.Tech IT 5th Sem — Study Space

A Notion-inspired exam preparation web app built with **Python + Streamlit** (`app.py`). It keeps the four subject syllabi, exam countdowns, revision planner, and PYQ checklist together with a clickable calendar and subject resource library.

## 📁 Folder Structure
```text
RGPV_5th_Sem_Exam_Tracker/
├── .vscode/
│   ├── launch.json             # Press F5 in VS Code to launch Streamlit
│   └── settings.json           # VS Code workspace settings
├── app.py                      # Full Streamlit web app
├── rgpv_5th_sem_tracker.html   # Minimal standalone preview
├── requirements.txt            # Python dependencies
└── README.md                   # Setup & customization guide
```

## 🚀 How to Run in VS Code
1. Open the folder containing `app.py` in **VS Code**.
2. Open the VS Code terminal (`Ctrl + ~`), create a virtual environment, and install dependencies:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Start the app:
   ```bash
   streamlit run app.py
   ```
   *(Or press **F5** in VS Code using the pre-configured launch profile.)*
4. Open the local URL printed by Streamlit in your browser.

## ✨ Features
- **Four original subjects and syllabus checklists**: OS, Computer Network, Theory of Computation, and Artificial Intelligence; track notes and PYQs separately and add custom topics.
- **Editable exam and semester-end dates**: Change dates in the sidebar or select a calendar day and assign an exam. Date changes save automatically.
- **Clickable monthly study calendar**: Navigate months, select a day, and add, complete, or remove revision tasks.
- **Resource library per subject**: Add YouTube video links and upload PYQ folders or individual PDF, Office, image, text, and ZIP files.
- **Local persistence**: Progress and dates are stored in `tracker_data.json`; uploaded files are stored in a `resources/` folder beside `app.py`.

### Uploading your PYQs
In the app, open **Resource Library**, select a subject, and choose a folder from your computer (such as Downloads) or select individual files. The app copies the selected files into its local `resources/` folder; it cannot read your Downloads folder directly from the browser. Back up `tracker_data.json` and `resources/` together to preserve your progress and uploads.

`rgpv_5th_sem_tracker.html` is only a minimal offline preview. Use `streamlit run app.py` for the full calendar, persistence, and resource-upload features.
