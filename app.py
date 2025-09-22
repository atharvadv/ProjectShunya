from flask import Flask, render_template, jsonify, send_file, request
from flask_cors import CORS
import os
import tempfile
import time
import threading
import hashlib
import uuid
import platform
from certificate_utils import generate_certificate_data, generate_pdf_certificate

app = Flask(__name__)
CORS(app)

# Global variable to track wipe progress
active_sessions = {}


# --------------------------
# Wipe Session Class
# --------------------------
class WipeSession:
    def __init__(self, session_id):
        self.session_id = session_id
        self.progress = 0
        self.status = "Initializing"
        self.current_pass = 0
        self.total_passes = 3
        self.device_info = {}
        self.completed = False
        self.certificate_data = None


# --------------------------
# Flask Routes
# --------------------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/system-info', methods=['GET'])
def get_system_info():
    """Get simulated system information"""
    system_info = {
        "os": platform.system(),
        "os_version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "drives": [
            {"name": "C:", "size": "500 GB", "type": "SSD"},
            {"name": "D:", "size": "1 TB", "type": "HDD"}
        ]
    }
    return jsonify(system_info)


@app.route('/api/start-wipe', methods=['POST'])
def start_wipe():
    """Start the wipe process"""
    data = request.json
    session_id = str(uuid.uuid4())

    # Create new wipe session
    session = WipeSession(session_id)
    session.device_info = data.get('device_info', {})
    active_sessions[session_id] = session

    # Start wipe in background thread
    thread = threading.Thread(target=perform_wipe, args=(session_id,))
    thread.start()

    return jsonify({"session_id": session_id, "status": "started"})


@app.route('/api/wipe-progress/<session_id>', methods=['GET'])
def get_wipe_progress(session_id):
    """Get current wipe progress"""
    if session_id not in active_sessions:
        return jsonify({"error": "Session not found"}), 404

    session = active_sessions[session_id]
    return jsonify({
        "progress": session.progress,
        "status": session.status,
        "current_pass": session.current_pass,
        "total_passes": session.total_passes,
        "completed": session.completed
    })


@app.route('/api/download-certificate/<session_id>/<format>', methods=['GET'])
def download_certificate(session_id, format):
    """Download certificate in specified format"""
    if session_id not in active_sessions:
        return jsonify({"error": "Session not found"}), 404

    session = active_sessions[session_id]
    if not session.completed or not session.certificate_data:
        return jsonify({"error": "Certificate not ready"}), 400

    if format == 'json':
        return jsonify(session.certificate_data)
    elif format == 'pdf':
        pdf_path = generate_pdf_certificate(session.certificate_data)
        return send_file(pdf_path, as_attachment=True, download_name=f"wipe_certificate_{session_id}.pdf")
    else:
        return jsonify({"error": "Invalid format"}), 400


@app.route('/api/verify-certificate/<certificate_id>', methods=['GET'])
def verify_certificate(certificate_id):
    """Return certificate info for QR verification"""
    for session in active_sessions.values():
        if session.certificate_data and session.certificate_data["certificate_id"] == certificate_id:
            return jsonify({
                "status": "valid",
                "certificate_id": certificate_id,
                "session_id": session.session_id,
                "verification_hash": session.certificate_data["verification_hash"]
            })
    return jsonify({"status": "invalid", "certificate_id": certificate_id}), 404


# --------------------------
# Wipe Logic
# --------------------------
def perform_wipe(session_id):
    """Simulate the wipe process"""
    session = active_sessions[session_id]

    try:
        # Create a temporary file to 'wipe'
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b"This is sample data to simulate wiping.\n" * 1000)
            temp_file_path = temp_file.name

        session.status = "Preparing device"
        session.progress = 10
        time.sleep(2)

        # Simulate multi-pass overwrite
        for pass_num in range(1, session.total_passes + 1):
            session.current_pass = pass_num
            session.status = f"Overwriting data - Pass {pass_num} of {session.total_passes}"

            for i in range(20):
                with open(temp_file_path, 'wb') as f:
                    f.write(os.urandom(os.path.getsize(temp_file_path)))
                session.progress = 10 + (pass_num - 1) * 30 + (i + 1) * 1.5
                time.sleep(0.1)

        session.status = "Verifying erasure"
        session.progress = 95
        time.sleep(2)

        # Generate verification hash
        with open(temp_file_path, 'rb') as f:
            verification_hash = hashlib.sha256(f.read()).hexdigest()

        # Clean up
        os.remove(temp_file_path)

        # Generate certificate data
        session.certificate_data = generate_certificate_data(
            session.session_id,
            verification_hash,
            session.device_info
        )

        session.status = "Complete"
        session.progress = 100
        session.completed = True

    except Exception as e:
        session.status = f"Error: {str(e)}"
        session.completed = True


# --------------------------
# Main
# --------------------------
if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)

