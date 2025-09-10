from flask import Flask, render_template, request, send_file, redirect, url_for
import io, re, sqlite3
from reportlab.pdfgen import canvas
from docx import Document
app = Flask(__name__, template_folder="templates")

DB="ai_jobs.db"
def init_db():
    conn=sqlite3.connect(DB); conn.executescript('''CREATE TABLE IF NOT EXISTS apps(id INTEGER PRIMARY KEY, company TEXT, role TEXT, status TEXT)'''); conn.commit(); conn.close()
init_db()

def extract_keywords(text):
    words=re.findall(r'[a-zA-Z0-9]+', text.lower()); stop=set(["the","and","for","with","that","this","from","your"]); return [w for w in words if w not in stop]

@app.route("/", methods=["GET","POST"])
def index():
    if request.method=="POST":
        resume=request.form.get("resume",""); jd=request.form.get("jd","")
        r=set(extract_keywords(resume)); j=extract_keywords(jd); matched=[w for w in j if w in r]; missing=[w for w in j if w not in r]
        score=int(len(matched)/(len(j)+1)*100)
        result={"score":score,"matched":matched,"missing":missing,"tailored": resume + "\n\nSuggested: " + ", ".join(missing[:20])}
        # store in session via hidden simple approach (fileless)
        return render_template("optimize.html", result=result)
    conn=sqlite3.connect(DB); cur=conn.cursor(); cur.execute("SELECT * FROM apps ORDER BY id DESC"); apps=cur.fetchall(); conn.close()
    return render_template("index.html", apps=apps)

@app.route("/export_pdf", methods=["POST"])
def export_pdf():
    tailored=request.form.get("tailored","")
    buf=io.BytesIO(); c=canvas.Canvas(buf); c.drawString(72,750,"Tailored Resume"); c.drawString(72,730, tailored[:800]); c.save(); buf.seek(0)
    return send_file(buf, as_attachment=True, download_name="tailored.pdf", mimetype="application/pdf")

@app.route("/add_app", methods=["POST"])
def add_app():
    conn=sqlite3.connect(DB); conn.execute("INSERT INTO apps(company,role,status) VALUES(?,?,?)", (request.form.get("company",""), request.form.get("role",""), request.form.get("status","Applied"))); conn.commit(); conn.close()
    return redirect(url_for("index"))