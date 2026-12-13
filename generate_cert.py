
# Project: SecureChat - Secure Messaging Application
# Course: CPAN-226 Network Programming
# Group Members:
# Inderjeet Singh Gharu
# Abhinaas Singh
# Module: TLS Certificate Generation

import datetime
import ipaddress
from pathlib import Path

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

CERT_DIR = Path(__file__).resolve().parent / "certificates"
CERT_DIR.mkdir(exist_ok=True)

# Generate RSA private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

# Certificate information
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "CA"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "SecureChat"),
    x509.NameAttribute(NameOID.COMMON_NAME, "localhost")
])

now = datetime.datetime.now(datetime.timezone.utc)

# Generate self-signed certificate
certificate = (
    x509.CertificateBuilder()
    .subject_name(subject)
    .issuer_name(issuer)
    .public_key(private_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now - datetime.timedelta(minutes=5))
    .not_valid_after(now + datetime.timedelta(days=365))
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address("127.0.0.1"))
        ]),
        critical=False
    )
    .sign(private_key, hashes.SHA256())
)

# Save private key
(CERT_DIR / "server.key").write_bytes(
    private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
)

# Save certificate
(CERT_DIR / "server.crt").write_bytes(
    certificate.public_bytes(serialization.Encoding.PEM)
)

print("=" * 50)
print("    SECURECHAT - CERTIFICATE GENERATION")
print("=" * 50)
print("RSA 2048-bit private key generated.")
print("SHA-256 certificate generated.")
print("Certificate validity: 365 days.")
print("Certificate: certificates/server.crt")
print("Private key: certificates/server.key")
print("Certificate generation successful!")
print("=" * 50)
