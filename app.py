from flask import Flask, render_template, jsonify, send_file, request
from flask_cors import CORS
import json
import hashlib
import os
import tempfile
import time
import datetime
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import qrcode
import io
import base64
import threading
import uuid

app = Flask(__name__)
CORS(app)

# Global variable to track wipe progress
wipe_progress = {}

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

# Store active sessions
active_sessions = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/system-info', methods=['GET'])
def get_system_info():
    """Get simulated system information"""
    import platform
    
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
        for pass_num in range(1, 4):
            session.current_pass = pass_num
            session.status = f"Overwriting data - Pass {pass_num} of 3"
            
            # Simulate progress for each pass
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
            session_id,
            verification_hash,
            session.device_info
        )
        
        session.status = "Complete"
        session.progress = 100
        session.completed = True
        
    except Exception as e:
        session.status = f"Error: {str(e)}"
        session.completed = True

def generate_certificate_data(session_id, verification_hash, device_info):
    """Generate certificate data with digital signature"""
    # Generate ECDSA key pair
    private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
    public_key = private_key.public_key()
    
    # Prepare certificate data
    cert_data = {
        "certificate_id": str(uuid.uuid4()),
        "session_id": session_id,
        "device_info": device_info,
        "wipe_method": "NIST SP 800-88 Clear (3-pass overwrite)",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "status": "Success",
        "verification_hash": verification_hash,
        "standard_compliance": "NIST SP 800-88 Rev. 1",
        "issuer": "SecureWipe Pro v1.0"
    }
    
    # Sign the data
    data_str = json.dumps(cert_data, sort_keys=True)
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    digest.update(data_str.encode())
    signature = private_key.sign(digest.finalize(), ec.ECDSA(hashes.SHA256()))
    
    cert_data["signature"] = signature.hex()
    cert_data["public_key"] = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    
    return cert_data

def generate_pdf_certificate(cert_data):
    """Generate PDF certificate with QR code"""
    pdf_path = f"temp_certificate_{cert_data['session_id']}.pdf"
    
    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter
    
    # Add header
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "SecureWipe Certificate")
    
    # Add logo/watermark (simulated)
    c.setFillColorRGB(0.9, 0.9, 0.9)
    c.setFont("Helvetica", 60)
    c.drawString(150, 400, "VERIFIED")
    c.setFillColorRGB(0, 0, 0)
    
    # Certificate details
    c.setFont("Helvetica", 12)
    y_position = height - 100
    
    details = [
        ("Certificate ID:", cert_data['certificate_id']),
        ("Session ID:", cert_data['session_id']),
        ("Date & Time:", cert_data['timestamp']),
        ("Wipe Method:", cert_data['wipe_method']),
        ("Compliance:", cert_data['standard_compliance']),
        ("Status:", cert_data['status']),
        ("Verification Hash:", cert_data['verification_hash'][:32] + "..."),
        ("Device OS:", cert_data['device_info'].get('os', 'Unknown')),
    ]
    
    for label, value in details:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_position, label)
        c.setFont("Helvetica", 12)
        c.drawString(200, y_position, value)
        y_position -= 25
    
    # Add QR code for verification
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    verification_url = f"https://securewipe.verify/{cert_data['certificate_id']}"
    qr.add_data(verification_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    c.drawImage(ImageReader(img_buffer), 400, height - 250, width=150, height=150)
    c.setFont("Helvetica", 10)
    c.drawString(400, height - 270, "Scan to verify")
    
    # Add signature
    c.setFont("Helvetica", 10)
    c.drawString(50, 100, "Digital Signature:")
    c.setFont("Courier", 8)
    sig_lines = [cert_data['signature'][i:i+80] for i in range(0, len(cert_data['signature']), 80)]
    y_pos = 80
    for line in sig_lines[:3]:  # Show first 3 lines
        c.drawString(50, y_pos, line)
        y_pos -= 10
    
    # Footer
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(50, 30, "This certificate verifies complete data sanitization per NIST SP 800-88 standards")
    
    c.save()
    return pdf_path

if __name__ == '__main__':
    app.run(debug=True, port=5000)