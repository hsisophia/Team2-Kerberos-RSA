"""A · 本機示範設定。帳密為虛構；金鑰於首次載入時隨機產生，重新啟動即作廢。"""
from secrets import token_bytes

USERS: dict[str, str] = {"alice": "DemoOnly!2", "bob": "DemoOnly!3"}

TGS_ID = "tgs"
SERVICE_ID = "files"
CLIENT_ADDR = "127.0.0.1"

TGT_TTL = 300
SERVICE_TTL = 120
MAX_SKEW = 60

TGS_KEY: bytes = token_bytes(32)
SERVICE_KEY: bytes = token_bytes(32)
