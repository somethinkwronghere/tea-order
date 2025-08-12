import os

# Installation directory
INSTALL_DIR = r"C:\CaySiparis"

# Network
DEFAULT_SERVER_IP = '192.168.1.107'
SERVER_PORT = 12345

# Files (computed at runtime, kept here as keys)
PRICES_FILE_NAME = "prices.json"
USER_CONFIG_FILE_NAME = "user_config.json"
ORDER_LOG_FILE_NAME = "siparisler_client.jsonl"  # JSON Lines for lightweight logging
FREQUENT_ORDERS_FILE_NAME = "frequent_orders.json"

# Security
USER_PASSWORD = "123"
ADMIN_PASSWORD = "bbtbbt123"

# UI
REFRESH_RATE_MS = 1000

# Networking backoff
MAX_RETRY_COUNT = 3
RECONNECT_DELAY_S = 5


