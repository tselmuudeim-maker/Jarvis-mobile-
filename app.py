import json, os, subprocess, sys
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
TASKS_FILE = DATA / "tasks.json"
PIN = os.getenv("JARVIS_PIN", "2468")

app = FastAPI(title="JARVIS Local Assistant")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

class ChatRequest(BaseModel):
    message: str

class TaskRequest(BaseModel):
    task: str

def check_pin(x_jarvis_pin: str | None):
    if x_jarvis_pin != PIN:
        raise HTTPException(status_code=401, detail="Incorrect JARVIS PIN")

def load_tasks():
    if not TASKS_FILE.exists():
        return []
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_tasks(tasks):
    TASKS_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/status")
def status(x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    return {"status": "online", "time": datetime.now().strftime("%H:%M:%S"), "platform": sys.platform}

@app.post("/api/chat")
def chat(req: ChatRequest, x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    msg = req.message.strip()
    low = msg.lower()
    now = datetime.now()
    if not msg:
        return {"reply": "I didn't receive a message."}
    if any(k in low for k in ["hello", "hi jarvis", "hey jarvis"]):
        reply = "Hello. JARVIS systems are online. What can I help you with?"
    elif "time" in low:
        reply = "The current PC time is " + now.strftime("%H:%M") + "."
    elif "date" in low or "today" in low:
        reply = "Today is " + now.strftime("%A, %d %B %Y") + "."
    elif "help" in low or "what can you do" in low:
        reply = "I can tell you the time and date, keep a task list, and open a small set of approved Windows apps. AI chat can be added in the next stage."
    else:
        reply = ("I can handle basic local commands so far. Try: 'What time is it?', "
                 "'What's the date?', 'show help', or add a task using the Tasks panel.")
    return {"reply": reply}

@app.get("/api/tasks")
def get_tasks(x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    return {"tasks": load_tasks()}

@app.post("/api/tasks")
def add_task(req: TaskRequest, x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    task = req.task.strip()
    if not task:
        raise HTTPException(status_code=400, detail="Task cannot be empty")
    tasks = load_tasks()
    tasks.append({"id": len(tasks) + 1, "task": task, "done": False})
    save_tasks(tasks)
    return {"tasks": tasks}

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    tasks = [t for t in load_tasks() if t["id"] != task_id]
    save_tasks(tasks)
    return {"tasks": tasks}

@app.post("/api/open/{app_name}")
def open_app(app_name: str, x_jarvis_pin: str | None = Header(default=None)):
    check_pin(x_jarvis_pin)
    # Deliberately restricted allowlist: no arbitrary shell commands.
    allowed = {
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "paint": ["mspaint.exe"],
        "explorer": ["explorer.exe"],
    }
    if sys.platform != "win32":
        raise HTTPException(status_code=400, detail="App launching is configured for Windows.")
    if app_name not in allowed:
        raise HTTPException(status_code=400, detail="That app is not on the approved list.")
    try:
        subprocess.Popen(allowed[app_name], shell=False)
        return {"message": f"Opening {app_name}."}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not open app: {exc}")
