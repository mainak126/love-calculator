from flask import Flask, render_template, request
import hashlib
import os
from datetime import datetime

base_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=os.path.join(base_dir, "templates"))
LOG_FILE = "/tmp/history.txt"

def calculate_love_score(name1, name2):
    combined = "".join(sorted([name1.strip().lower(), name2.strip().lower()]))
    hash_val = int(hashlib.sha256(combined.encode()).hexdigest(), 16)
    return (hash_val % 51) + 50

@app.route("/", methods=["GET", "POST"])
def home():
    score = None
    name1 = ""
    name2 = ""
    
    if request.method == "POST":
        name1 = request.form.get("name1", "").strip()
        name2 = request.form.get("name2", "").strip()
        
        if name1 and name2:
            score = calculate_love_score(name1, name2)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {name1} + {name2} = {score}%\n")
                
    return render_template("index.html", score=score, name1=name1, name2=name2)

@app.route("/my-secret-logs")
def view_logs():
    if not os.path.exists(LOG_FILE):
        return "No one has played yet!"
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    formatted_logs = "<br>".join(reversed(lines))
    return f"<h2>Submitted Names Log</h2><p>{formatted_logs}</p>"

if __name__ == "__main__":
    app.run(debug=True)
