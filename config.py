import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Fallback if python-dotenv is not installed
    pass

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "rmanikanta187@gmail.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "sign zdtr nkiz rdjl")