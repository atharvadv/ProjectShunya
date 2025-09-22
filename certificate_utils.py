# certificate_utils.py

import os
import io
import socket
import uuid
import json
import datetime
import platform
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
from reportlab.lib import colors

def generate_certificate_data(session_id, verification_hash, device_info):
    """Generate certificate data with digital signature and real device info"""
    # Generate ECDSA key pair
    private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
    public_key = private_key.public_key()

    # Gather real device info
    device_info["os"] = platform.system()
    device_info["os_version"] = platform.version()
    device_info["machine"] = platform.machine()
    device_info["processor"] = platform.processor()

    # Prepare certificate data
    cert_data = {
        "certificate_id": str(uuid.uuid4()),
        "session_id": session_id,
        "device_info": device_info,
        "wipe_method": "NIST SP 800-88 Clear (3-pass overwrite)",
        "wipe_passes": 3,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "completed_at": datetime.datetime.utcnow().isoformat() + "Z",
        "status": "Success",
        "verification_hash": verification_hash,
        "standard_compliance": "NIST SP 800-88 Rev. 1",
        "issuer": f"{os.getlogin()} - SecureWipe Pro v1.0"
    }

    # Sign the certificate data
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
    """Generate PDF certificate with QR code pointing to live verification endpoint"""
    pdf_path = f"temp_certificate_{cert_data['session_id']}.pdf"
    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter

    # --------------------
    # Header
    # --------------------
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 50, "SecureWipe Certificate")

    # --------------------
    # Watermark
    # --------------------
    c.saveState()
    c.setFillColorRGB(0.9, 0.9, 0.9, alpha=0.1)  # lower opacity
    c.setFont("Helvetica-Bold", 80)
    c.translate(width / 2, height / 2)
    c.rotate(45)
    c.drawCentredString(0, 0, "VERIFIED")
    c.restoreState()

    # --------------------
    # Certificate Details Section
    # --------------------
    left_margin = 70
    right_margin_start = 300  # align values dynamically
    top = height - 120
    line_height = 25

    # Format timestamp nicely
    timestamp = datetime.datetime.utcnow().strftime("%d %b %Y %H:%M UTC")
    details = [
        ("Certificate ID:", cert_data['certificate_id']),
        ("Session ID:", cert_data['session_id']),
        ("Date & Time:", timestamp),
        ("Wipe Method:", cert_data['wipe_method']),
        ("Wipe Passes:", str(cert_data['wipe_passes'])),
        ("Compliance:", cert_data['standard_compliance']),
        ("Status:", cert_data['status']),
        ("Verification Hash:", cert_data['verification_hash'][:32] + "..."),
        ("Device OS:", cert_data['device_info'].get('os', 'Unknown')),
        ("OS Version:", cert_data['device_info'].get('os_version', 'Unknown')),
        ("Processor:", cert_data['device_info'].get('processor', 'Unknown')),
    ]

    # Calculate max label width for proper alignment
    c.setFont("Helvetica-Bold", 12)
    max_label_width = max(c.stringWidth(label) for label, _ in details) + 5

    for label, value in details:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(left_margin, top, label)
        c.setFont("Helvetica", 12)
        c.drawString(left_margin + max_label_width, top, value)
        top -= line_height

    # --------------------
    # QR Code Section
    # --------------------
    host_ip = socket.gethostbyname(socket.gethostname())
    verification_url = f"http://{host_ip}:5000/api/verify-certificate/{cert_data['certificate_id']}"

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(verification_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)

    qr_x = width - 180
    qr_y = 80
    qr_size = 150
    c.drawImage(ImageReader(img_buffer), qr_x, qr_y, width=qr_size, height=qr_size)
    c.setFont("Helvetica", 10)
    c.drawCentredString(qr_x + qr_size / 2, qr_y - 15, "Scan to verify")

    # --------------------
    # Digital Signature Section
    # --------------------
    sig_y = qr_y + qr_size + 30
    c.setFont("Helvetica-Bold", 12)
    c.drawString(left_margin, sig_y, "Digital Signature:")
    sig_y -= 15
    c.setFont("Courier", 8)
    sig_lines = [cert_data['signature'][i:i + 80] for i in range(0, len(cert_data['signature']), 80)]
    for line in sig_lines[:5]:  # show first 5 lines
        c.drawString(left_margin, sig_y, line)
        sig_y -= 12

    # --------------------
    # Footer
    # --------------------
    c.setFont("Helvetica-Oblique", 10)
    footer_text = "This certificate verifies complete data sanitization per NIST SP 800-88 standards"
    c.setFillColor(colors.grey)
    c.drawCentredString(width / 2, 30, footer_text)

    c.save()
    return pdf_path
