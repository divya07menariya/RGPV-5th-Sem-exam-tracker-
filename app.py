import calendar
import hashlib
import json
import os
import uuid
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="RGPV Study Space",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HIGH-CONTRAST DARK STYLING ---
st.markdown("""
<style>
    :root {
        color-scheme: dark;
    }
    html, body, [class*="css"] {
        font-family: 'Inter', 'Segoe UI', sans-serif;
        color: #edf2fa;
    }
    .stApp, [data-testid="stAppViewContainer"] {
        background: #0b1220;
        color: #edf2fa;
    }
    [data-testid="stSidebar"] {
        background: #111b2c;
        border-right: 1px solid #283750;
    }
    [data-testid="stHeader"] {
        background: rgba(11, 18, 32, 0.94);
    }
    .main-header {
        background: linear-gradient(120deg, #16243a 0%, #1b2d49 100%);
        padding: 1.6rem 2rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        border: 1px solid #344966;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.24);
    }
    .main-header h1 {
        color: #f8fafc !important;
    }
    .main-header p {
        color: #c1ccdc !important;
    }
    .subject-card {
        padding: 1.2rem;
        border-radius: 16px;
        margin-bottom: 1rem;
        border: 1px solid #35445c;
    }
    .os-card { background-color: #142a23; border-left: 6px solid #49c98b; }
    .cn-card { background-color: #14263d; border-left: 6px solid #59aaff; }
    .toc-card { background-color: #261e38; border-left: 6px solid #bd8cff; }
    .ai-card { background-color: #302619; border-left: 6px solid #ffbd59; }
    .countdown-box {
        background-color: #131f32;
        border: 1px solid #35445c;
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    div[data-testid="stMetric"] {
        background: #131f32;
        border: 1px solid #2b3b54;
        padding: 0.9rem 1rem;
        border-radius: 14px;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18);
    }
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricDelta"] {
        color: #edf2fa !important;
    }
    [data-testid="stCaptionContainer"] {
        color: #b6c3d6 !important;
    }
    [data-testid="stExpander"] {
        background: #111d30;
        border: 1px solid #2b3b54;
        border-radius: 12px;
    }
    .stButton > button {
        color: #edf2fa;
        background: #1a2940;
        border: 1px solid #40536f;
        border-radius: 10px;
    }
    .stButton > button:hover {
        color: #ffffff;
        background: #243855;
        border-color: #79b8ff;
    }
    [data-baseweb="input"] > div,
    [data-baseweb="textarea"] > div,
    [data-baseweb="select"] > div {
        background: #17243a;
        border-color: #465a76;
    }
    input, textarea {
        color: #f3f6fc !important;
    }
    [data-testid="stTabs"] button {
        color: #b9c6d9;
        border-radius: 10px 10px 0 0;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #ffffff;
        background: #1a2940;
    }
    a {
        color: #83c2ff !important;
    }
    hr {
        border-color: #2b3b54;
    }
</style>
""", unsafe_allow_html=True)

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "tracker_data.json"
RESOURCES_DIR = APP_DIR / "resources"
ALLOWED_RESOURCE_TYPES = [
    "pdf", "doc", "docx", "ppt", "pptx", "txt", "png", "jpg", "jpeg",
    "webp", "zip",
]

DEFAULT_DATA = {
    "exam_dates": {
        "Operating System (IT-501)": "2026-12-16",
        "Computer Network (IT-502)": "2026-12-19",
        "Theory of Computation (IT-503)": "2026-12-23",
        "Artificial Intelligence (IT-504)": "2026-12-27"
    },
    "semester_end_date": "2026-12-27",
    "resources": [],
    "syllabus": {
        "Operating System (IT-501)": {
            "color": "os-card",
            "badge": "🟢 Pastel Green",
            "units": {
                "Unit 1: Introduction & OS Structures": [
                    {"topic": "OS Types (Batch, Time-Sharing, Distributed, Real-Time)", "done": False, "pyq": False},
                    {"topic": "System Calls, Dual Mode Operation & Kernel Structures", "done": False, "pyq": False}
                ],
                "Unit 2: Process Management & Scheduling": [
                    {"topic": "Process States, PCB & Context Switching", "done": False, "pyq": False},
                    {"topic": "CPU Scheduling Algorithms (FCFS, SJF, SRTF, RR, Priority)", "done": False, "pyq": False},
                    {"topic": "Threads & Multithreading Models", "done": False, "pyq": False}
                ],
                "Unit 3: Process Synchronization & Deadlocks": [
                    {"topic": "Critical Section, Semaphores & Classical Problems (Producer-Consumer, Dining Philosophers)", "done": False, "pyq": False},
                    {"topic": "Deadlock Conditions, RAG, Banker's Algorithm & Recovery", "done": False, "pyq": False}
                ],
                "Unit 4: Memory Management": [
                    {"topic": "Contiguous Allocation, Paging, Segmentation & TLB", "done": False, "pyq": False},
                    {"topic": "Virtual Memory, Demand Paging & Page Replacement (FIFO, LRU, Optimal)", "done": False, "pyq": False},
                    {"topic": "Thrashing & Working Set Model", "done": False, "pyq": False}
                ],
                "Unit 5: Storage & File Systems": [
                    {"topic": "Disk Scheduling Algorithms (FCFS, SSTF, SCAN, C-SCAN, LOOK)", "done": False, "pyq": False},
                    {"topic": "File Allocation Methods & Free Space Management", "done": False, "pyq": False}
                ]
            }
        },
        "Computer Network (IT-502)": {
            "color": "cn-card",
            "badge": "🔵 Pastel Blue",
            "units": {
                "Unit 1: Physical Layer & Reference Models": [
                    {"topic": "OSI vs TCP/IP Reference Models", "done": False, "pyq": False},
                    {"topic": "Transmission Media, Multiplexing (FDM, TDM, WDM) & Switching", "done": False, "pyq": False}
                ],
                "Unit 2: Data Link Layer": [
                    {"topic": "Framing, Error Detection & Correction (CRC, Hamming Code)", "done": False, "pyq": False},
                    {"topic": "Flow Control (Stop & Wait, Go-Back-N, Selective Repeat)", "done": False, "pyq": False},
                    {"topic": "MAC Protocols (ALOHA, CSMA/CD, CSMA/CA) & Ethernet", "done": False, "pyq": False}
                ],
                "Unit 3: Network Layer": [
                    {"topic": "IPv4 Addressing, Subnetting, CIDR & IPv6 Basics", "done": False, "pyq": False},
                    {"topic": "Routing Algorithms (Distance Vector, Link State, Dijkstra, Bellman-Ford)", "done": False, "pyq": False},
                    {"topic": "Congestion Control & ARP/RARP/ICMP", "done": False, "pyq": False}
                ],
                "Unit 4: Transport Layer": [
                    {"topic": "TCP vs UDP, 3-Way Handshake & Header Formats", "done": False, "pyq": False},
                    {"topic": "TCP Flow Control & Congestion Control (Slow Start, AIMD)", "done": False, "pyq": False}
                ],
                "Unit 5: Application Layer": [
                    {"topic": "DNS, HTTP/HTTPS, FTP, SMTP, POP3 & IMAP", "done": False, "pyq": False},
                    {"topic": "Network Security Basics & Cryptography Overview", "done": False, "pyq": False}
                ]
            }
        },
        "Theory of Computation (IT-503)": {
            "color": "toc-card",
            "badge": "🟣 Pastel Purple",
            "units": {
                "Unit 1: Finite Automata": [
                    {"topic": "DFA, NFA, Epsilon-NFA & Equivalence Conversions", "done": False, "pyq": False},
                    {"topic": "Minimization of DFA (Myhill-Nerode / Table Filling)", "done": False, "pyq": False},
                    {"topic": "Moore and Mealy Machines & Interconversion", "done": False, "pyq": False}
                ],
                "Unit 2: Regular Expressions & Languages": [
                    {"topic": "Regular Expressions, Arden's Theorem & FA to RE", "done": False, "pyq": False},
                    {"topic": "Pumping Lemma for Regular Languages & Closure Properties", "done": False, "pyq": False}
                ],
                "Unit 3: Context-Free Grammars (CFG)": [
                    {"topic": "Derivations, Parse Trees, Ambiguity & Simplification of CFG", "done": False, "pyq": False},
                    {"topic": "Normal Forms (Chomsky Normal Form - CNF & Greibach Normal Form - GNF)", "done": False, "pyq": False},
                    {"topic": "Pumping Lemma for CFLs", "done": False, "pyq": False}
                ],
                "Unit 4: Pushdown Automata (PDA)": [
                    {"topic": "Deterministic & Non-Deterministic PDA (DPDA vs NPDA)", "done": False, "pyq": False},
                    {"topic": "Acceptance by Final State & Empty Stack, CFG to PDA", "done": False, "pyq": False}
                ],
                "Unit 5: Turing Machines & Decidability": [
                    {"topic": "Turing Machine Design, Variants & Church-Turing Thesis", "done": False, "pyq": False},
                    {"topic": "Halting Problem, Decidability, P vs NP Overview", "done": False, "pyq": False}
                ]
            }
        },
        "Artificial Intelligence (IT-504)": {
            "color": "ai-card",
            "badge": "🟠 Pastel Peach",
            "units": {
                "Unit 1: Introduction & Intelligent Agents": [
                    {"topic": "Foundations of AI, PEAS & Agent Types", "done": False, "pyq": False},
                    {"topic": "Problem Formulation & State Space Search", "done": False, "pyq": False}
                ],
                "Unit 2: Search Strategies & Game Playing": [
                    {"topic": "Uninformed Search (BFS, DFS, UCS, IDS)", "done": False, "pyq": False},
                    {"topic": "Informed/Heuristic Search (Greedy Best-First, A*, AO*, Hill Climbing)", "done": False, "pyq": False},
                    {"topic": "Adversarial Search: Minimax & Alpha-Beta Pruning", "done": False, "pyq": False}
                ],
                "Unit 3: Knowledge Representation & Logic": [
                    {"topic": "Propositional Logic, First-Order Predicate Logic (FOPL) & Resolution", "done": False, "pyq": False},
                    {"topic": "Semantic Networks, Frames & Conceptual Dependency", "done": False, "pyq": False}
                ],
                "Unit 4: Reasoning Under Uncertainty": [
                    {"topic": "Bayes' Theorem & Bayesian Belief Networks", "done": False, "pyq": False},
                    {"topic": "Fuzzy Logic & Dempster-Shafer Theory", "done": False, "pyq": False}
                ],
                "Unit 5: Learning, Planning & NLP": [
                    {"topic": "Expert Systems Architecture & Planning (STRIPS)", "done": False, "pyq": False},
                    {"topic": "Basics of Machine Learning, Neural Networks & NLP", "done": False, "pyq": False}
                ]
            }
        }
    },
    "todos": [
        {"date": str(date.today()), "task": "Solve OS Unit 2 CPU Scheduling PYQs", "done": False},
        {"date": str(date.today()), "task": "Revise TOC DFA Minimization & Moore/Mealy", "done": False}
    ]
}

def load_data():
    if DATA_FILE.exists():
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.loads(json.dumps(DEFAULT_DATA))

    changed = False
    if "semester_end_date" not in data:
        data["semester_end_date"] = max(data["exam_dates"].values())
        changed = True
    if "resources" not in data:
        data["resources"] = []
        changed = True
    for task in data["todos"]:
        if "id" not in task:
            task["id"] = uuid.uuid4().hex
            changed = True
    for subject in data["syllabus"].values():
        for topics in subject["units"].values():
            for topic in topics:
                if "id" not in topic:
                    topic["id"] = uuid.uuid4().hex
                    changed = True
    if changed:
        save_data(data)
    return data

def save_data(data):
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def get_resource_path(relative_path):
    resources_root = RESOURCES_DIR.resolve()
    file_path = (APP_DIR / relative_path).resolve()
    if os.path.commonpath((str(resources_root), str(file_path))) != str(resources_root):
        raise ValueError("The saved resource path is outside the resources folder.")
    return file_path

def is_youtube_url(value):
    parsed = urlparse(value.strip())
    host = parsed.netloc.lower().split(":")[0]
    return parsed.scheme in {"http", "https"} and host in {
        "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be",
    }

if "tracker_data" not in st.session_state:
    st.session_state.tracker_data = load_data()

data = st.session_state.tracker_data

pending_exam_date = st.session_state.pop("pending_exam_date_update", None)
if pending_exam_date:
    subject_name, exam_date = pending_exam_date
    st.session_state[f"date_{subject_name}"] = date.fromisoformat(exam_date)
for subject_name, exam_date in data["exam_dates"].items():
    st.session_state.setdefault(
        f"date_{subject_name}",
        date.fromisoformat(exam_date),
    )
st.session_state.setdefault(
    "semester_end_date_input",
    date.fromisoformat(data["semester_end_date"]),
)

# --- HEADER ---
st.markdown("""
<div class="main-header">
    <h1 style="margin:0; color:#f8fafc;">🎓 Your RGPV Study Space</h1>
    <p style="margin:0.3rem 0 0 0; color:#c1ccdc;">A calm home for your syllabus, exam calendar, revision plan, videos, and PYQs.</p>
</div>
""", unsafe_allow_html=True)

# --- SIDEBAR: EDITABLE EXAM DATES ---
with st.sidebar:
    st.header("🗓️ Exam dates")
    today = date.today()
    dates_changed = False
    for subj in data["exam_dates"]:
        new_date = st.date_input(
            subj.split(" (")[0],
            key=f"date_{subj}"
        )
        formatted_date = new_date.isoformat()
        if formatted_date != data["exam_dates"][subj]:
            data["exam_dates"][subj] = formatted_date
            dates_changed = True
        days_left = (new_date - today).days
        status = f"{days_left} days to go" if days_left >= 0 else "Completed"
        st.caption(f"{new_date.strftime('%d %b %Y')} · {status}")

    st.divider()
    st.subheader("Semester end")
    end_sem_date = st.date_input(
        "Final / end-sem date",
        key="semester_end_date_input",
    )
    if end_sem_date.isoformat() != data["semester_end_date"]:
        data["semester_end_date"] = end_sem_date.isoformat()
        dates_changed = True
    semester_days_left = (end_sem_date - today).days
    st.caption(
        f"{semester_days_left} days to go"
        if semester_days_left >= 0
        else "Semester end date has passed"
    )
    if dates_changed:
        save_data(data)
        st.toast("Dates saved", icon="✅")

    st.divider()
    if st.button("💾 Save All Progress", use_container_width=True):
        save_data(data)
        st.success("Saved to tracker_data.json!")

# --- OVERALL PROGRESS METRICS ---
total_topics = 0
completed_topics = 0
pyq_completed = 0

for subj, s_info in data["syllabus"].items():
    for unit, topics in s_info["units"].items():
        for t in topics:
            total_topics += 1
            if t["done"]:
                completed_topics += 1
            if t["pyq"]:
                pyq_completed += 1

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Syllabus Topics", total_topics)
m2.metric("Topics Covered", f"{completed_topics}/{total_topics}", f"{round((completed_topics/total_topics)*100)}%")
m3.metric("PYQs Solved", f"{pyq_completed}/{total_topics}", f"{round((pyq_completed/total_topics)*100)}%")
future_exam_days = [
    (date.fromisoformat(d) - today).days
    for d in data["exam_dates"].values()
    if date.fromisoformat(d) >= today
]
nearest_days = min(future_exam_days) if future_exam_days else None
m4.metric("Next Exam", f"{nearest_days} days" if nearest_days is not None else "All done")

st.progress(completed_topics / total_topics if total_topics else 0)

# --- SUBJECTS, CALENDAR, AND RESOURCES ---
subjects = list(data["syllabus"].keys())
tabs = st.tabs(subjects + ["📅 Study Calendar", "📚 Resource Library", "➕ Add Custom Topic"])

for i, (subj, s_info) in enumerate(data["syllabus"].items()):
    with tabs[i]:
        st.markdown(f"""
        <div class="subject-card {s_info['color']}">
            <h3 style="margin:0;">{subj} &nbsp; <span style="font-size:0.85rem; font-weight:500;">({s_info['badge']})</span></h3>
        </div>
        """, unsafe_allow_html=True)

        for unit, topics in s_info["units"].items():
            with st.expander(f"📖 {unit}", expanded=True):
                for topic_obj in topics:
                    c1, c2, c3 = st.columns([0.64, 0.18, 0.18])
                    c1.write(f"**{topic_obj['topic']}**")
                    done_val = c2.checkbox("Notes Done", value=topic_obj["done"], key=f"topic_{topic_obj['id']}_done")
                    pyq_val = c3.checkbox("PYQ Solved", value=topic_obj["pyq"], key=f"topic_{topic_obj['id']}_pyq")
                    if done_val != topic_obj["done"] or pyq_val != topic_obj["pyq"]:
                        topic_obj["done"] = done_val
                        topic_obj["pyq"] = pyq_val
                        save_data(data)

with tabs[len(subjects)]:
    st.subheader("Your study calendar")
    st.caption("Click a day to plan revision or move an exam. Your date changes save automatically.")
    if "calendar_selected_date" not in st.session_state:
        st.session_state.calendar_selected_date = today
    if "calendar_month" not in st.session_state:
        st.session_state.calendar_month = today.replace(day=1)
    if "calendar_last_selected_date" not in st.session_state:
        st.session_state.calendar_last_selected_date = st.session_state.calendar_selected_date

    calendar_month = st.session_state.calendar_month
    nav_left, nav_today, nav_right = st.columns([1, 1, 6])
    if nav_left.button("← Previous", key="calendar_prev"):
        st.session_state.calendar_month = (
            calendar_month.replace(day=1) - timedelta(days=1)
        ).replace(day=1)
        st.rerun()
    if nav_today.button("Today", key="calendar_today"):
        st.session_state.calendar_month = today.replace(day=1)
        st.session_state.calendar_selected_date = today
        st.rerun()
    if nav_right.button("Next →", key="calendar_next"):
        next_month = calendar_month.replace(day=28) + timedelta(days=4)
        st.session_state.calendar_month = next_month.replace(day=1)
        st.rerun()

    st.markdown(f"### {calendar.month_name[calendar_month.month]} {calendar_month.year}")
    weekday_columns = st.columns(7)
    for column, weekday in zip(weekday_columns, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        column.markdown(f"**{weekday}**")

    month_weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(
        calendar_month.year, calendar_month.month
    )
    for week in month_weeks:
        day_columns = st.columns(7)
        for day_column, day_value in zip(day_columns, week):
            in_month = day_value.month == calendar_month.month
            has_exam = any(
                exam_date == day_value.isoformat()
                for exam_date in data["exam_dates"].values()
            )
            has_semester_end = data["semester_end_date"] == day_value.isoformat()
            task_count = sum(task["date"] == day_value.isoformat() for task in data["todos"])
            day_label = f"● {day_value.day}" if day_value == st.session_state.calendar_selected_date else str(day_value.day)
            if day_column.button(
                day_label,
                key=f"calendar_day_{day_value.isoformat()}",
                disabled=not in_month,
                type="primary" if day_value == st.session_state.calendar_selected_date else "secondary",
                use_container_width=True,
            ):
                st.session_state.calendar_selected_date = day_value
                st.rerun()
            markers = []
            if has_exam:
                markers.append("🎓")
            if has_semester_end:
                markers.append("🏁")
            if task_count:
                markers.append(f"📝 {task_count}")
            day_column.caption(" ".join(markers) if markers else " ")

    selected_date = st.date_input("Selected day", key="calendar_selected_date")
    if selected_date != st.session_state.calendar_last_selected_date:
        st.session_state.calendar_last_selected_date = selected_date
        st.session_state.calendar_month = selected_date.replace(day=1)
        st.rerun()

    st.divider()
    selected_iso = selected_date.isoformat()
    exams_on_day = [
        subject for subject, exam_date in data["exam_dates"].items()
        if exam_date == selected_iso
    ]
    if exams_on_day:
        st.info("Exam scheduled: " + ", ".join(exams_on_day))
    else:
        st.caption("No exam scheduled for this day.")

    move_subject = st.selectbox("Move an exam to this day", subjects, key="calendar_move_subject")
    if st.button("Set exam date", key="calendar_set_exam"):
        data["exam_dates"][move_subject] = selected_iso
        st.session_state.pending_exam_date_update = (move_subject, selected_iso)
        save_data(data)
        st.success(f"{move_subject} is now scheduled for {selected_date.strftime('%d %b %Y')}.")
        st.rerun()

    st.markdown(f"#### 📝 Plan for {selected_date.strftime('%A, %d %B')}")
    task_input_col, task_button_col = st.columns([4, 1])
    new_task = task_input_col.text_input(
        "Add a revision or PYQ task",
        placeholder="e.g. Revise CN subnetting",
        key=f"calendar_task_input_{selected_iso}",
        label_visibility="collapsed",
    )
    if task_button_col.button("Add task", key=f"calendar_add_task_{selected_iso}", use_container_width=True):
        if new_task.strip():
            data["todos"].append({
                "id": uuid.uuid4().hex,
                "date": selected_iso,
                "task": new_task.strip(),
                "done": False,
            })
            save_data(data)
            st.rerun()
        else:
            st.warning("Enter a task before adding it.")

    day_todos = [
        (index, task) for index, task in enumerate(data["todos"])
        if task["date"] == selected_iso
    ]
    if not day_todos:
        st.caption("Nothing planned yet. Add a task above to get started.")
    for index, task in day_todos:
        task_col, delete_col = st.columns([0.9, 0.1])
        checked = task_col.checkbox(
            task["task"],
            value=task["done"],
            key=f"calendar_todo_{task.get('id', index)}",
        )
        if checked != task["done"]:
            data["todos"][index]["done"] = checked
            save_data(data)
        if delete_col.button("✕", key=f"calendar_delete_todo_{task.get('id', index)}"):
            data["todos"].pop(index)
            save_data(data)
            st.rerun()

with tabs[len(subjects) + 1]:
    st.subheader("Resource library")
    st.caption("Keep useful videos and PYQ files close to the subject you are studying.")
    resource_subject = st.selectbox(
        "Subject",
        subjects,
        key="resource_subject",
    )
    with st.expander("▶️ Add a YouTube video", expanded=True):
        video_title = st.text_input(
            "Video title",
            placeholder="e.g. CPU scheduling explained",
            key="youtube_video_title",
        )
        video_url = st.text_input(
            "YouTube URL",
            placeholder="https://www.youtube.com/watch?v=...",
            key="youtube_video_url",
        )
        if st.button("Save video link", key="save_youtube"):
            if not video_title.strip() or not video_url.strip():
                st.warning("Add both a title and a YouTube URL.")
            elif not is_youtube_url(video_url):
                st.error("Enter a valid YouTube URL (youtube.com or youtu.be).")
            else:
                data["resources"].append({
                    "id": uuid.uuid4().hex,
                    "kind": "youtube",
                    "subject": resource_subject,
                    "title": video_title.strip(),
                    "url": video_url.strip(),
                })
                save_data(data)
                st.success("Video saved to your resource library.")
                st.rerun()

    with st.expander("📂 Upload PYQ folder or files", expanded=False):
        st.caption("Choose a folder from your computer (for example, Downloads) or select individual files.")
        folder_uploads = st.file_uploader(
            "Choose a PYQ folder",
            type=ALLOWED_RESOURCE_TYPES,
            accept_multiple_files="directory",
            key="pyq_folder_uploads",
        )
        individual_uploads = st.file_uploader(
            "Or choose individual PYQ files",
            type=ALLOWED_RESOURCE_TYPES,
            accept_multiple_files=True,
            key="pyq_files_uploads",
        )
        if st.button("Save PYQ files", key="save_pyqs"):
            uploads = list(folder_uploads or []) + list(individual_uploads or [])
            if not uploads:
                st.warning("Choose a folder or at least one file to upload.")
            else:
                RESOURCES_DIR.mkdir(parents=True, exist_ok=True)
                saved_count = 0
                skipped_count = 0
                for uploaded_file in uploads:
                    file_bytes = uploaded_file.getvalue()
                    digest = hashlib.sha256(file_bytes).hexdigest()
                    duplicate = any(
                        item.get("kind") == "file"
                        and item.get("subject") == resource_subject
                        and item.get("sha256") == digest
                        for item in data["resources"]
                    )
                    if duplicate:
                        skipped_count += 1
                        continue
                    file_name = Path(uploaded_file.name.replace("\\", "/")).name
                    safe_name = "".join(
                        character for character in file_name
                        if character.isalnum() or character in " ._-()"
                    ).strip()
                    if not safe_name:
                        safe_name = "pyq-file"
                    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
                    target_path = RESOURCES_DIR / stored_name
                    with target_path.open("wb") as resource_file:
                        resource_file.write(file_bytes)
                    data["resources"].append({
                        "id": uuid.uuid4().hex,
                        "kind": "file",
                        "subject": resource_subject,
                        "name": safe_name,
                        "path": target_path.relative_to(APP_DIR).as_posix(),
                        "sha256": digest,
                    })
                    saved_count += 1
                save_data(data)
                st.success(f"Saved {saved_count} file(s)." + (f" Skipped {skipped_count} duplicate(s)." if skipped_count else ""))
                st.rerun()

    st.divider()
    subject_resources = [
        resource for resource in data["resources"]
        if resource.get("subject") == resource_subject
    ]
    if not subject_resources:
        st.info("No resources saved for this subject yet.")
    for resource in subject_resources:
        resource_id = resource.get("id", resource.get("url", resource.get("path", resource.get("title", "resource"))))
        with st.container(border=True):
            resource_col, action_col = st.columns([0.82, 0.18])
            if resource.get("kind") == "youtube":
                resource_col.markdown(f"**▶️ {resource['title']}**")
                resource_col.video(resource["url"])
            else:
                resource_col.markdown(f"**📄 {resource.get('name', 'PYQ file')}**")
                try:
                    resource_path = get_resource_path(resource["path"])
                    if resource_path.is_file():
                        resource_col.download_button(
                            "Download / open file",
                            data=resource_path.read_bytes(),
                            file_name=resource.get("name", resource_path.name),
                            key=f"download_{resource_id}",
                        )
                    else:
                        resource_col.warning("This file is missing from the local resources folder.")
                except (KeyError, ValueError) as error:
                    resource_col.error(f"Cannot open this resource: {error}")
            if action_col.button("Remove", key=f"remove_resource_{resource_id}"):
                if resource.get("kind") == "file":
                    try:
                        resource_path = get_resource_path(resource["path"])
                        if resource_path.is_file():
                            resource_path.unlink()
                    except (KeyError, ValueError, OSError) as error:
                        st.error(f"Could not remove the saved file: {error}")
                        st.stop()
                data["resources"].remove(resource)
                save_data(data)
                st.rerun()

with tabs[-1]:
    st.subheader("Add New Topic to Syllabus")
    sel_subj = st.selectbox("Select Subject", list(data["syllabus"].keys()))
    sel_unit = st.selectbox("Select Unit", list(data["syllabus"][sel_subj]["units"].keys()))
    custom_topic = st.text_input("Topic Name")
    if st.button("Add Topic") and custom_topic.strip():
        data["syllabus"][sel_subj]["units"][sel_unit].append({
            "id": uuid.uuid4().hex,
            "topic": custom_topic.strip(),
            "done": False,
            "pyq": False
        })
        save_data(data)
        st.success(f"Added '{custom_topic}' to {sel_subj}!")
        st.rerun()

    with st.expander("Remove a topic"):
        remove_subj = st.selectbox(
            "Select Subject",
            list(data["syllabus"].keys()),
            key="remove_topic_subject",
        )
        remove_unit = st.selectbox(
            "Select Unit",
            list(data["syllabus"][remove_subj]["units"].keys()),
            key=f"remove_topic_unit_{remove_subj}",
        )
        remove_topics = data["syllabus"][remove_subj]["units"][remove_unit]
        if remove_topics:
            topic_counts = {}
            for topic in remove_topics:
                topic_counts[topic["topic"]] = topic_counts.get(topic["topic"], 0) + 1
            topic_labels = {}
            for index, topic in enumerate(remove_topics):
                label = topic["topic"]
                if topic_counts[label] > 1:
                    label = f"{label} (#{index + 1})"
                topic_labels[topic["id"]] = label
            selected_topic_id = st.selectbox(
                "Select Topic",
                list(topic_labels),
                format_func=lambda topic_id: topic_labels[topic_id],
                key=f"remove_topic_{remove_subj}_{remove_unit}",
            )
            if st.button("Remove Topic", key="remove_selected_topic"):
                topic_index = next(
                    index for index, topic in enumerate(remove_topics)
                    if topic["id"] == selected_topic_id
                )
                remove_topics.pop(topic_index)
                save_data(data)
                st.rerun()
        else:
            st.info("There are no topics in this unit to remove.")
