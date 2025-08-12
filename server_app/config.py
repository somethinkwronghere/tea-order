import os

# Network
SERVER_PORT = 12345

# Cache
CACHE_TIMEOUT = 300  # 5 dakika

# Files
PRICES_FILE = "prices.json"
STOCK_FILE = "stock.json"
COMPUTERS_FILE = "computers.json"
COLORS_FILE = "colors.json"
FONT_SETTINGS_FILE = "font_settings.json"
MENU_FILE = "menu.json"
FLAVORS_FILE = "oralet_flavors.json"

# Orders storage (server-side)
# Single JSON Lines file to keep code and I/O lightweight
ORDER_LOG_FILE = "siparisler_server.jsonl"

# Server note persistence
SERVER_NOTE_FILE = "server_note.json"

# Sound
SOUND_FILE = r"C:\Users\GSB\Desktop\boop.mp3"

# Default font settings
DEFAULT_FONT_SETTINGS = {
    "CLIENT_NAME_SIZE": 18,
    "DATE_SIZE": 10,
    "ORDER_SIZE": 14,
    "NOTE_SIZE": 12,
    "PRICE_SIZE": 14,
}


