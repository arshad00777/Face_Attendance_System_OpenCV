import os,secrets,base64,hmac
from datetime import date
from functools import wraps
import cv2,numpy as np
from flask import Flask,render_template,request,session,redirect,url_for,jsonify,send_file,abort
from database import ROOT,connect,init
from modules.face_detection import faces
from modules.face_recognition import train,recognize
from modules.mark_attendance import mark
app=Flask(__name__); app.secret_key=secrets.token_hex(32); app.config['MAX_CONTENT_LENGTH']=3*1024*1024
init()
for folder in ['dataset','models','attendance']: (ROOT/folder).mkdir(exist_ok=True)
password=os.environ.get('ADMIN_PASSWORD','admin123')
@app.before_request
def csrf():
    if 'csrf' not in session: session['csrf']=secrets.token_hex(24)
    if request.method=='POST' and not hmac.compare_digest(session['csrf'],request.headers.get('X-CSRF-Token') or request.form.get('csrf','')): abort(403)
def auth(fn):
    @wraps(fn)
    def wrapper(*a,**k):
        if not session.get('admin'): return redirect(url_for('login'))
        return fn(*a,**k)
    return wrapper
@app.route('/login',methods=['GET','POST'])
def login():
    error=''
    if request.method=='POST':
        if request.form.get('username')=='admin' and hmac.compare_digest(request.form.get('password',''),password):
            session.clear(); session['admin']=True; return redirect('/')
        error='Invalid credentials'
    return render_template('login.html',error=error)
@app.post('/logout')
@auth
def logout(): session.clear(); return redirect('/login')
@app.get('/')
@auth
def dashboard():
    with connect() as db:
        students=db.execute('SELECT * FROM students ORDER BY id').fetchall(); present=db.execute('SELECT count(*) FROM attendance WHERE day=?',(date.today().isoformat(),)).fetchone()[0]
    return render_template('dashboard.html',students=students,present=present,trained=(ROOT/'models/face_model.yml').exists())
@app.route('/register',methods=['GET','POST'])
@auth
def register():
    error=''
    if request.method=='POST':
        try:
            sid=int(request.form['id']); name=request.form['name'].strip(); cls=request.form['class'].strip()
            if sid<=0 or not name or not cls or not request.form.get('consent'): raise ValueError('Valid details and consent required')
            with connect() as db: db.execute('INSERT INTO students VALUES(?,?,?)',(sid,name,cls))
            return redirect(url_for('capture',sid=sid))
        except Exception as e: error='Registration failed: check details or duplicate ID.'
    return render_template('register.html',error=error)
@app.get('/capture/<int:sid>')
@auth
def capture(sid):
    with connect() as db:
        if not db.execute('SELECT id FROM students WHERE id=?',(sid,)).fetchone(): abort(404)
    return render_template('camera.html',sid=sid)
@app.get('/scan')
@auth
def scan(): return render_template('camera.html',sid=None)
@app.post('/api/frame')
@auth
def frame():
    try:
        data=request.get_json(); raw=base64.b64decode(data['image'].split(',')[1]); im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR); found=faces(im)
        if len(found)!=1: return jsonify(message='Exactly one face must be visible.')
        sid=data.get('sid')
        if sid is not None:
            sid=int(sid)
            with connect() as db:
                if not db.execute('SELECT id FROM students WHERE id=?',(sid,)).fetchone(): abort(404)
            folder=ROOT/'dataset'/f'student_{sid}'; folder.mkdir(exist_ok=True)
            count=len(list(folder.glob('*.png')))
            if count<40: cv2.imwrite(str(folder/f'{secrets.token_hex(8)}.png'),found[0]); count+=1
            return jsonify(message=f'{count}/40 images saved',count=count)
        if not (ROOT/'models/face_model.yml').exists(): return jsonify(message='Train model first.')
        label=recognize(found[0])
        if label is None: return jsonify(message='Unknown face')
        with connect() as db: student=db.execute('SELECT name FROM students WHERE id=?',(label,)).fetchone()
        if not student: return jsonify(message='Unknown student')
        return jsonify(message=student['name']+(' — attendance marked' if mark(label) else ' — already marked today'))
    except Exception: return jsonify(message='Unable to process frame. Check camera and model.'),400
@app.post('/train')
@auth
def training():
    try: train(); return redirect('/')
    except ValueError as e: return str(e),400
@app.get('/attendance')
@auth
def attendance():
    day=request.args.get('day',date.today().isoformat())
    with connect() as db: rows=db.execute('SELECT s.*,a.time FROM students s LEFT JOIN attendance a ON s.id=a.student_id AND a.day=? ORDER BY s.id',(day,)).fetchall()
    return render_template('attendance.html',rows=rows,day=day)
@app.get('/export')
@auth
def export(): return send_file(ROOT/'attendance/attendance.csv',as_attachment=True)
if __name__=='__main__': app.run(host='127.0.0.1',port=5000,debug=False)
