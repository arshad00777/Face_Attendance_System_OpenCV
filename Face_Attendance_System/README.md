# FaceTrack — local face attendance prototype
Python 3.11 or 3.12 recommended. Open this folder in VS Code. Windows PowerShell:

```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ADMIN_PASSWORD="choose-your-own-password"
python app.py
```
Open http://127.0.0.1:5000. Username admin; password from environment (default admin123 for local demo only). Allow camera permission. Register consenting student, capture 40 samples, repeat for other students, train model on dashboard, then scan. Reports show one mark per student per day. CSV exports all marked records. SQLite is created automatically. Model file is generated after training; no pretrained identities or photos are included.

Local prototype only: LBPH threshold is illustrative and requires calibration; no liveness detection, so photos may fool it. Do not use as sole evidence for attendance decisions. Provide a non-biometric alternative. Obtain consent and protect local files. To erase all demo data, stop server, remove attendance.db, dataset student folders and model file, reset CSV. No production authentication, student/teacher login, manual correction or automatic late status. Not suitable for public hosting. Webcam testing requires real hardware and browser permissions.
