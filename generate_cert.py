#!/usr/bin/env python3
"""Generate self-signed SSL certificate for HTTPS"""

import subprocess
import os

CERT_DIR = os.path.dirname(os.path.abspath(__file__))
CERT_FILE = os.path.join(CERT_DIR, 'cert.pem')
KEY_FILE = os.path.join(CERT_DIR, 'key.pem')

def generate_certificate():
    """Generate self-signed certificate using OpenSSL"""
    
    if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
        print("✓ Certificate files already exist")
        print(f"  - {CERT_FILE}")
        print(f"  - {KEY_FILE}")
        return True
    
    print("Generating self-signed SSL certificate...")
    
    # Generate certificate valid for 365 days
    cmd = [
        'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
        '-keyout', KEY_FILE,
        '-out', CERT_FILE,
        '-days', '365',
        '-nodes',  # No password
        '-subj', '/CN=household-ai.local/O=Household AI/C=US',
        '-addext', 'subjectAltName=DNS:household-ai.local,DNS:localhost,IP:127.0.0.1'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Certificate generated successfully!")
            print(f"  - Certificate: {CERT_FILE}")
            print(f"  - Private key: {KEY_FILE}")
            print("\n⚠️  Note: This is a self-signed certificate.")
            print("   Your browser will show a security warning - click 'Advanced' and 'Proceed' to accept it.")
            return True
        else:
            print(f"❌ Error generating certificate: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ OpenSSL not found. Install it with: sudo apt install openssl")
        return False

if __name__ == "__main__":
    generate_certificate()

