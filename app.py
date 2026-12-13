from flask import Flask, render_template, request
from pymongo import MongoClient
import hashlib
import os
from datetime import datetime

base_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=os.path.join(base_dir, "templates"))

MONGO_URI = os.environ.get("MONGO_URI", "")

def get_collection():
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client["love_calculator_db"]
    return db["submissions"]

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
            try:
                logs_collection = get_collection()
                logs_collection.insert_one({
                    "timestamp": timestamp,
                    "name1": name1,
                    "name2": name2,
                    "score": score
                })
            except Exception as e:
                print("MongoDB Error:", e)
                
    return render_template("index.html", score=score, name1=name1, name2=name2)

@app.route("/my-secret-logs")
def view_logs():
    try:
        logs_collection = get_collection()
        entries = list(logs_collection.find().sort("_id", -1))
        if not entries:
            return "No one has played yet!"
        
        lines = [
            f"[{item['timestamp']}] {item['name1']} + {item['name2']} = {item['score']}%"
            for item in entries
        ]
        formatted_logs = "<br>".join(lines)
        return f"<h2>Submitted Names Log ({len(entries)} total)</h2><p>{formatted_logs}</p>"
    except Exception as e:
        return f"<h3>Database Connection Error:</h3><p>{e}</p>"

if __name__ == "__main__":
    app.run(debug=True)
