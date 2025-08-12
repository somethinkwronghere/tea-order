import json
import tkinter as tk
from tkinter import messagebox

from .config import FONT_SETTINGS_FILE, DEFAULT_FONT_SETTINGS


# Exposed font size variables to be used by server UI
CLIENT_NAME_SIZE = DEFAULT_FONT_SETTINGS["CLIENT_NAME_SIZE"]
DATE_SIZE = DEFAULT_FONT_SETTINGS["DATE_SIZE"]
ORDER_SIZE = DEFAULT_FONT_SETTINGS["ORDER_SIZE"]
NOTE_SIZE = DEFAULT_FONT_SETTINGS["NOTE_SIZE"]
PRICE_SIZE = DEFAULT_FONT_SETTINGS["PRICE_SIZE"]


def load_font_settings():
    """Load font size settings from JSON and update module globals."""
    global CLIENT_NAME_SIZE, DATE_SIZE, ORDER_SIZE, NOTE_SIZE, PRICE_SIZE
    try:
        with open(FONT_SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
            CLIENT_NAME_SIZE = settings.get("CLIENT_NAME_SIZE", DEFAULT_FONT_SETTINGS["CLIENT_NAME_SIZE"])
            DATE_SIZE = settings.get("DATE_SIZE", DEFAULT_FONT_SETTINGS["DATE_SIZE"])
            ORDER_SIZE = settings.get("ORDER_SIZE", DEFAULT_FONT_SETTINGS["ORDER_SIZE"])
            NOTE_SIZE = settings.get("NOTE_SIZE", DEFAULT_FONT_SETTINGS["NOTE_SIZE"])
            PRICE_SIZE = settings.get("PRICE_SIZE", DEFAULT_FONT_SETTINGS["PRICE_SIZE"])
            print("Yazı boyutu ayarları yüklendi")
    except FileNotFoundError:
        # Defaults and save
        CLIENT_NAME_SIZE = DEFAULT_FONT_SETTINGS["CLIENT_NAME_SIZE"]
        DATE_SIZE = DEFAULT_FONT_SETTINGS["DATE_SIZE"]
        ORDER_SIZE = DEFAULT_FONT_SETTINGS["ORDER_SIZE"]
        NOTE_SIZE = DEFAULT_FONT_SETTINGS["NOTE_SIZE"]
        PRICE_SIZE = DEFAULT_FONT_SETTINGS["PRICE_SIZE"]
        save_font_settings()
        print("Varsayılan yazı boyutu ayarları oluşturuldu")
    except Exception as e:
        print(f"Yazı boyutu ayarları yüklenirken hata: {e}")
        CLIENT_NAME_SIZE = DEFAULT_FONT_SETTINGS["CLIENT_NAME_SIZE"]
        DATE_SIZE = DEFAULT_FONT_SETTINGS["DATE_SIZE"]
        ORDER_SIZE = DEFAULT_FONT_SETTINGS["ORDER_SIZE"]
        NOTE_SIZE = DEFAULT_FONT_SETTINGS["NOTE_SIZE"]
        PRICE_SIZE = DEFAULT_FONT_SETTINGS["PRICE_SIZE"]


def save_font_settings():
    """Persist font size settings to JSON."""
    settings = {
        "CLIENT_NAME_SIZE": CLIENT_NAME_SIZE,
        "DATE_SIZE": DATE_SIZE,
        "ORDER_SIZE": ORDER_SIZE,
        "NOTE_SIZE": NOTE_SIZE,
        "PRICE_SIZE": PRICE_SIZE,
    }
    try:
        with open(FONT_SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=4)
        print("Yazı boyutu ayarları kaydedildi")
    except Exception as e:
        print(f"Yazı boyutu ayarları kaydedilirken hata: {e}")
        messagebox.showerror("Hata", "Ayarlar kaydedilirken bir hata oluştu!")


def manage_fonts():
    """Open font settings management window."""
    top = tk.Toplevel()
    top.title("Yazı Boyutu Ayarları")
    top.geometry("400x450")

    global CLIENT_NAME_SIZE, DATE_SIZE, ORDER_SIZE, NOTE_SIZE, PRICE_SIZE

    main_frame = tk.Frame(top)
    main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)

    tk.Label(main_frame, text="Yazı Boyutu Ayarları", font=("Arial", 14, "bold")).pack(pady=(0, 20))

    settings_frame = tk.Frame(main_frame)
    settings_frame.pack(fill=tk.BOTH, expand=True)

    entries = {}

    settings = [
        ("Müşteri İsmi Boyutu:", "CLIENT_NAME_SIZE", CLIENT_NAME_SIZE),
        ("Tarih Boyutu:", "DATE_SIZE", DATE_SIZE),
        ("Sipariş Boyutu:", "ORDER_SIZE", ORDER_SIZE),
        ("Not Boyutu:", "NOTE_SIZE", NOTE_SIZE),
        ("Fiyat Boyutu:", "PRICE_SIZE", PRICE_SIZE),
    ]

    for i, (label_text, key, current_value) in enumerate(settings):
        tk.Label(settings_frame, text=label_text, font=("Arial", 11)).grid(row=i, column=0, pady=10, padx=5, sticky="e")
        entry = tk.Entry(settings_frame, width=5, font=("Arial", 11))
        entry.insert(0, str(current_value))
        entry.grid(row=i, column=1, pady=10, padx=5)
        entries[key] = entry

        example_text = "Örnek"
        if "CLIENT_NAME" in key:
            example_text = "Müşteri-101"
        elif "DATE" in key:
            example_text = "2024-03-18"
        elif "ORDER" in key:
            example_text = "1x Çay"
        elif "NOTE" in key:
            example_text = "Not: Şekersiz"
        elif "PRICE" in key:
            example_text = "50.00 TL"

        tk.Label(settings_frame, text=f"Örnek: {example_text}", font=("Arial", current_value)).grid(
            row=i, column=2, pady=10, padx=(20, 5), sticky="w"
        )

    def save_settings():
        try:
            global CLIENT_NAME_SIZE, DATE_SIZE, ORDER_SIZE, NOTE_SIZE, PRICE_SIZE
            for key, entry in entries.items():
                value = int(entry.get())
                if value < 1 or value > 72:
                    raise ValueError("Yazı boyutu 1 ile 72 arasında olmalıdır!")

            CLIENT_NAME_SIZE = int(entries["CLIENT_NAME_SIZE"].get())
            DATE_SIZE = int(entries["DATE_SIZE"].get())
            ORDER_SIZE = int(entries["ORDER_SIZE"].get())
            NOTE_SIZE = int(entries["NOTE_SIZE"].get())
            PRICE_SIZE = int(entries["PRICE_SIZE"].get())

            save_font_settings()
            messagebox.showinfo("Başarılı", "Yazı boyutları kaydedildi!")
            top.destroy()
        except ValueError as e:
            messagebox.showerror("Hata", str(e))

    button_frame = tk.Frame(main_frame)
    button_frame.pack(pady=20)

    tk.Button(button_frame, text="Kaydet", command=save_settings, font=("Arial", 11), bg="#4CAF50", fg="white", width=10).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="İptal", command=top.destroy, font=("Arial", 11), bg="#f44336", fg="white", width=10).pack(side=tk.LEFT, padx=5)


