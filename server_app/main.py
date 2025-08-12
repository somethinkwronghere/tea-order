import socket
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime
import threading
import time
import ctypes
import subprocess
import os
import json
from collections import deque
import pygame

from server_app.gui import create_gui as gui_create_gui, display_order as gui_display_order
import server_app.fonts as fonts
from server_app.files import append_order_event, write_server_note, read_server_note
from server_app.admin import (
    load_prices as admin_load_prices,
    save_prices as admin_save_prices,
    load_stock as admin_load_stock,
    save_stock as admin_save_stock,
    load_menu as admin_load_menu,
    save_menu as admin_save_menu,
    load_flavors as admin_load_flavors,
    save_flavors as admin_save_flavors,
)

from server_app.config import (
    SERVER_PORT as CFG_SERVER_PORT,
    PRICES_FILE as CFG_PRICES_FILE,
    COMPUTERS_FILE as CFG_COMPUTERS_FILE,
    COLORS_FILE as CFG_COLORS_FILE,
    FONT_SETTINGS_FILE as CFG_FONT_SETTINGS_FILE,
    DEFAULT_FONT_SETTINGS as CFG_DEFAULT_FONT_SETTINGS,
    CACHE_TIMEOUT as CFG_CACHE_TIMEOUT,
    SOUND_FILE as CFG_SOUND_FILE,
)


# Varsayılan Sunucu Ayarları
SERVER_PORT = CFG_SERVER_PORT

# Performans iyileştirmeleri
MAX_ORDERS = 100  # Maksimum sipariş sayısı
orders = deque(maxlen=MAX_ORDERS)  # Liste yerine deque kullanımı

# Önbellekleme için dictionary
cache = {
    'prices': None,
    'computers': None,
    'stock': None,
    'menu': None,
    'last_update': 0
}

CACHE_TIMEOUT = CFG_CACHE_TIMEOUT

# Ürün fiyatları (varsayılan)
product_prices = {
    "Çay": 1,
    "Büyük Çay": 2,
    "Kahve (sade)": 4,
    "Kahve (orta)": 4,
    "Kahve (şekerli)": 4,
    "Duble Kahve (sade)": 8,
    "Duble Kahve (orta)": 8,
    "Duble Kahve (şekerli)": 8,
    "Duble Az Telveli Kahve (sade)": 5,
    "Duble Az Telveli Kahve (orta)": 5,
    "Duble Az Telveli Kahve (şekerli)": 5,
    "Madensuyu": 5,
    "Meyveli Madensuyu": 6,
    "Sıcak Su": 1,
    "Su": 1,
    "Ihlamur": 1,
    "Büyük Ihlamur": 2,
    "Oralet (portakal)": 1,
    "Oralet (kuşburnu)": 1,
    "Oralet (elma)": 1,
    "Oralet (kiwi)": 1,
    "Oralet (karadut)": 1,
    "Oralet (atom)": 1,
    "Kış Çayı": 1
}

# Menü: Diğer içecekler listesi
other_drinks = [
    "Meyveli Madensuyu",
    "Madensuyu",
    "Sıcak Su",
    "Su",
    "Kış Çayı",
    "Ihlamur",
    "Büyük Ihlamur",
]

# Oralet aromaları
oralet_flavors = [
    "portakal",
    "kuşburnu",
    "elma",
    "kiwi",
    "karadut",
    "atom",
]

# Siparişler ve bilgisayar sipariş geçmişi
computer_names = []
computer_orders = {name: [] for name in computer_names}
product_stock = {
    "Çay": True,
    "Büyük Çay": True,
    "Kahve (sade)": True,
    "Kahve (orta)": True,
    "Kahve (şekerli)": True,
    "Duble Kahve (sade)": True,
    "Duble Kahve (orta)": True,
    "Duble Kahve (şekerli)": True,
    "Duble Az Telveli Kahve (sade)": True,
    "Duble Az Telveli Kahve (orta)": True,
    "Duble Az Telveli Kahve (şekerli)": True,
    "Madensuyu": True,
    "Meyveli Madensuyu": True,
    "Sıcak Su": True,
    "Su": True,
    "Ihlamur": True,
    "Büyük Ihlamur": True,
    "Oralet (portakal)": True,
    "Oralet (kuşburnu)": True,
    "Oralet (elma)": True,
    "Oralet (kiwi)": True,
    "Oralet (karadut)": True,
    "Oralet (atom)": True,
    "Kış Çayı": True
}

active_orders = {}
client_sockets = {}
note_content = ""
active_order_count = 0
server_socket = None
root = None
order_frame = None

"""Kalıcı kayıtlar artık JSON Lines dosyasına yazılıyor."""
PRICES_FILE = CFG_PRICES_FILE
COMPUTERS_FILE = CFG_COMPUTERS_FILE
COLORS_FILE = CFG_COLORS_FILE
FONT_SETTINGS_FILE = CFG_FONT_SETTINGS_FILE

SOUND_FILE = CFG_SOUND_FILE

DEFAULT_FONT_SETTINGS = CFG_DEFAULT_FONT_SETTINGS

"""Excel kaldırıldı, not ve siparişler JSON üzerinden yönetilir."""


def manage_fonts():
    fonts.manage_fonts()


def load_prices():
    global product_prices
    admin_load_prices(product_prices)


def save_prices():
    admin_save_prices(product_prices)


def load_stock():
    global product_stock
    admin_load_stock(product_stock)


def save_stock():
    admin_save_stock(product_stock)


def load_menu():
    global other_drinks
    other_drinks = admin_load_menu(other_drinks)
    # Menüde olup fiyat/stock sözlüklerinde olmayan ürünleri ekle
    for item in other_drinks:
        if item not in product_prices:
            product_prices[item] = 0.0
        if item not in product_stock:
            product_stock[item] = True
    save_prices()
    save_stock()


def save_menu():
    admin_save_menu({'other_drinks': other_drinks})


def load_flavors():
    global oralet_flavors
    oralet_flavors = admin_load_flavors(oralet_flavors)


def save_flavors():
    admin_save_flavors(oralet_flavors)


def broadcast_prices():
    if not client_sockets:
        return
    prices_str = json.dumps(product_prices, ensure_ascii=False)
    dead_clients = []
    for client_name, client_socket in client_sockets.items():
        try:
            client_socket.send(f"UPDATE_PRICES:{prices_str}".encode('utf-8'))
        except Exception:
            dead_clients.append(client_name)
    for client in dead_clients:
        del client_sockets[client]


def broadcast_stock():
    if not client_sockets:
        return
    stock_status = json.dumps(product_stock, ensure_ascii=False)
    dead_clients = []
    for client_name, client_socket in client_sockets.items():
        try:
            client_socket.send(f"UPDATE_STOCK:{stock_status}".encode('utf-8'))
        except Exception:
            dead_clients.append(client_name)
    for client in dead_clients:
        del client_sockets[client]


def broadcast_menu():
    if not client_sockets:
        return
    try:
        menu_payload = json.dumps({'other_drinks': other_drinks, 'oralet_flavors': oralet_flavors}, ensure_ascii=False)
    except Exception:
        return
    dead_clients = []
    for client_name, client_socket in client_sockets.items():
        try:
            client_socket.send(f"UPDATE_MENU:{menu_payload}".encode('utf-8'))
        except Exception:
            dead_clients.append(client_name)
    for client in dead_clients:
        del client_sockets[client]


def manage_prices():
    top = tk.Toplevel()
    top.title("Fiyat Yönetimi")
    top.geometry("800x600")

    main_frame = tk.Frame(top)
    main_frame.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(main_frame)
    scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    def update_price(product, entry):
        try:
            new_price = float(entry.get())
            if new_price < 0:
                raise ValueError("Fiyat negatif olamaz")
            product_prices[product] = new_price
            save_prices()
            broadcast_prices()
            messagebox.showinfo("Başarılı", f"{product} için yeni fiyat kaydedildi: {new_price} TL")
        except ValueError as e:
            messagebox.showerror("Hata", f"Geçerli bir fiyat girin: {str(e)}")

    def _broadcast_prices_ui():
        prices_str = json.dumps(product_prices, ensure_ascii=False)
        for client_socket in client_sockets.values():
            try:
                client_socket.send(f"UPDATE_PRICES:{prices_str}".encode('utf-8'))
            except Exception as e:
                print(f"Fiyat güncelleme gönderilirken hata: {e}")

    headers = ["Ürün", "Mevcut Fiyat (TL)", "Yeni Fiyat", "İşlem"]
    for col, header in enumerate(headers):
        tk.Label(scrollable_frame, text=header, font=("Arial", 12, "bold"), bg="#f0f0f0",
                 width=20 if col == 0 else 15).grid(row=0, column=col, padx=5, pady=10, sticky="ew")

    for idx, (product, price) in enumerate(sorted(product_prices.items()), 1):
        tk.Label(scrollable_frame, text=product, font=("Arial", 11), anchor="w").grid(row=idx, column=0, padx=10, pady=5, sticky="w")
        tk.Label(scrollable_frame, text=f"{price:.2f}", font=("Arial", 11)).grid(row=idx, column=1, padx=10, pady=5)
        price_entry = tk.Entry(scrollable_frame, width=15, font=("Arial", 11))
        price_entry.insert(0, str(price))
        price_entry.grid(row=idx, column=2, padx=10, pady=5)
        update_btn = tk.Button(scrollable_frame, text="Güncelle",
                               command=lambda p=product, e=price_entry: update_price(p, e),
                               font=("Arial", 11), bg="#4CAF50", fg="white")
        update_btn.grid(row=idx, column=3, padx=10, pady=5)

    def show_current_prices():
        prices_text = "\n".join([f"{product}: {price:.2f} TL" for product, price in sorted(product_prices.items())])
        messagebox.showinfo("Mevcut Fiyatlar", prices_text)

    button_frame = tk.Frame(scrollable_frame)
    button_frame.grid(row=len(product_prices) + 1, column=0, columnspan=4, pady=20)
    tk.Button(button_frame, text="Mevcut Fiyatları Göster", command=show_current_prices,
              font=("Arial", 11), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Kapat", command=top.destroy,
              font=("Arial", 11), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)

    canvas.pack(side="left", fill="both", expand=True, padx=5)
    scrollbar.pack(side="right", fill="y")


def manage_menu():
    top = tk.Toplevel()
    top.title("Menü Yönetimi (Diğer İçecekler + Oralet Aromaları)")
    top.geometry("700x520")

    frame = tk.Frame(top)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # Sol: Diğer içecekler
    drinks_lb = tk.Listbox(frame, font=("Arial", 12))
    drinks_lb.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
    sb1 = tk.Scrollbar(frame, orient="vertical", command=drinks_lb.yview)
    sb1.pack(side=tk.LEFT, fill=tk.Y)
    drinks_lb.config(yscrollcommand=sb1.set)

    # Sağ: Oralet aromaları
    flavors_lb = tk.Listbox(frame, font=("Arial", 12))
    flavors_lb.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)
    sb2 = tk.Scrollbar(frame, orient="vertical", command=flavors_lb.yview)
    sb2.pack(side=tk.RIGHT, fill=tk.Y)
    flavors_lb.config(yscrollcommand=sb2.set)

    def refresh():
        drinks_lb.delete(0, tk.END)
        for item in other_drinks:
            drinks_lb.insert(tk.END, item)
        flavors_lb.delete(0, tk.END)
        for f in oralet_flavors:
            flavors_lb.insert(tk.END, f)

    def add_item():
        name = simpledialog.askstring("Ekle", "İçecek adı:")
        if name:
            other_drinks.append(name)
            # Fiyat/ stok sözlüklerine ekle ve yayınla
            if name not in product_prices:
                product_prices[name] = 0.0
            if name not in product_stock:
                product_stock[name] = True
            save_menu()
            save_prices()
            save_stock()
            broadcast_menu()
            broadcast_prices()
            broadcast_stock()
            refresh()

    def edit_item():
        sel = drinks_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        current = other_drinks[idx]
        name = simpledialog.askstring("Düzenle", "Yeni ad:", initialvalue=current)
        if name:
            other_drinks[idx] = name
            # Mevcut fiyat/stok değerlerini taşır
            if name not in product_prices:
                product_prices[name] = product_prices.pop(current, 0.0)
            else:
                # hedef zaten varsa eskiyi sil
                product_prices.pop(current, None)
            if name not in product_stock:
                product_stock[name] = product_stock.pop(current, True)
            else:
                product_stock.pop(current, None)
            save_menu()
            save_prices()
            save_stock()
            broadcast_menu()
            broadcast_prices()
            broadcast_stock()
            refresh()

    def delete_item():
        sel = drinks_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        del other_drinks[idx]
        save_menu()
        broadcast_menu()
        refresh()

    # Aromalar işlemleri
    def add_flavor():
        name = simpledialog.askstring("Aroma Ekle", "Aroma adı:")
        if name:
            oralet_flavors.append(name)
            # Fiyat/stok sözlüklerine Oralet (name) anahtarını ekle
            key = f"Oralet ({name})"
            if key not in product_prices:
                product_prices[key] = 0.0
            if key not in product_stock:
                product_stock[key] = True
            save_prices()
            save_stock()
            save_flavors()
            broadcast_menu()
            broadcast_prices()
            broadcast_stock()
            refresh()

    def edit_flavor():
        sel = flavors_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        current = oralet_flavors[idx]
        name = simpledialog.askstring("Aroma Düzenle", "Yeni ad:", initialvalue=current)
        if name:
            oralet_flavors[idx] = name
            old_key = f"Oralet ({current})"
            new_key = f"Oralet ({name})"
            if new_key not in product_prices:
                product_prices[new_key] = product_prices.pop(old_key, 0.0)
            else:
                product_prices.pop(old_key, None)
            if new_key not in product_stock:
                product_stock[new_key] = product_stock.pop(old_key, True)
            else:
                product_stock.pop(old_key, None)
            save_prices()
            save_stock()
            save_flavors()
            broadcast_menu()
            broadcast_prices()
            broadcast_stock()
            refresh()

    def delete_flavor():
        sel = flavors_lb.curselection()
        if not sel:
            return
        idx = sel[0]
        current = oralet_flavors.pop(idx)
        # İlgili fiyat/stock kayıtlarını da temizleyelim (isteğe bağlı; şimdilik siliyoruz)
        key = f"Oralet ({current})"
        product_prices.pop(key, None)
        product_stock.pop(key, None)
        save_prices()
        save_stock()
        save_flavors()
        broadcast_menu()
        broadcast_prices()
        broadcast_stock()
        refresh()

    btn_frame = tk.Frame(top)
    btn_frame.pack(pady=10)
    tk.Button(btn_frame, text="İçecek Ekle", command=add_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="İçecek Düzenle", command=edit_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="İçecek Sil", command=delete_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Aroma Ekle", command=add_flavor).pack(side=tk.LEFT, padx=20)
    tk.Button(btn_frame, text="Aroma Düzenle", command=edit_flavor).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Aroma Sil", command=delete_flavor).pack(side=tk.LEFT, padx=5)

    refresh()


def manage_computers():
    global computer_names, computer_colors, computer_orders
    top = tk.Toplevel()
    top.title("Bilgisayar/Kişi Yönetimi")
    top.geometry("600x500")

    frame = tk.Frame(top)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    listbox = tk.Listbox(frame, font=("Arial", 12))
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    sb = tk.Scrollbar(frame, orient="vertical", command=listbox.yview)
    sb.pack(side=tk.RIGHT, fill=tk.Y)
    listbox.config(yscrollcommand=sb.set)

    def refresh():
        listbox.delete(0, tk.END)
        for name in computer_names:
            listbox.insert(tk.END, name)

    def save_all():
        save_computers()
        save_colors()

    def add_item():
        name = simpledialog.askstring("Ekle", "İsim girin:")
        if name and name not in computer_names:
            computer_names.append(name)
            # Renk ataması
            try:
                import random
                if 'computer_colors' not in globals() or computer_colors is None:
                    globals()['computer_colors'] = {}
                if name not in computer_colors:
                    computer_colors[name] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
            except Exception:
                pass
            computer_orders[name] = []
            save_all()
            refresh()

    def edit_item():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        old = computer_names[idx]
        new = simpledialog.askstring("Düzenle", "Yeni isim:", initialvalue=old)
        if new and new != old:
            computer_names[idx] = new
            # Renk anahtarını taşı
            if old in computer_colors and new not in computer_colors:
                computer_colors[new] = computer_colors.pop(old)
            elif old in computer_colors:
                computer_colors.pop(old, None)
            # Sipariş geçmişi anahtarını taşı
            if old in computer_orders and new not in computer_orders:
                computer_orders[new] = computer_orders.pop(old)
            else:
                computer_orders.pop(old, None)
            save_all()
            refresh()

    def delete_item():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        name = computer_names.pop(idx)
        computer_colors.pop(name, None)
        computer_orders.pop(name, None)
        save_all()
        refresh()

    def move_up():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx == 0:
            return
        computer_names[idx-1], computer_names[idx] = computer_names[idx], computer_names[idx-1]
        save_all()
        refresh()
        listbox.selection_set(idx-1)

    def move_down():
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx >= len(computer_names) - 1:
            return
        computer_names[idx+1], computer_names[idx] = computer_names[idx], computer_names[idx+1]
        save_all()
        refresh()
        listbox.selection_set(idx+1)

    btn = tk.Frame(top)
    btn.pack(pady=10)
    tk.Button(btn, text="Ekle", command=add_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn, text="Düzenle", command=edit_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn, text="Sil", command=delete_item).pack(side=tk.LEFT, padx=5)
    tk.Button(btn, text="Yukarı", command=move_up).pack(side=tk.LEFT, padx=15)
    tk.Button(btn, text="Aşağı", command=move_down).pack(side=tk.LEFT, padx=5)

    refresh()

def save_order(order_time, client_name, order, note):
    global active_order_count, active_orders
    try:
        active_orders[order_time] = {
            'client_name': client_name.strip(),
            'order': order.strip(),
            'note': note.strip()
        }
        active_order_count = len(active_orders)
    except Exception as e:
        print(f"Sipariş kaydedilirken hata: {e}")


def log_order_created(order_time, client_name, order, note, total_price):
    event = {
        "type": "ORDER_CREATED",
        "order_time": order_time,
        "client_name": client_name,
        "order": order,
        "note": note,
        "total_price": total_price,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    append_order_event(event)


def log_order_update(order_time, status, delivery_time):
    event = {
        "type": "ORDER_UPDATED",
        "order_time": order_time,
        "status": status,
        "delivery_time": delivery_time,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    append_order_event(event)


def show_last_4_orders():
    # orders deque en son 100 sipariş metnini tutuyor; son 4'ünü gösterelim
    last_4_orders = list(orders)[-4:]
    orders_text = "\n\n".join(last_4_orders)
    top = tk.Toplevel()
    top.title("Son 4 Sipariş")
    message = tk.Message(top, text=orders_text, width=600, font=("Arial", 12))
    message.pack(padx=20, pady=20)
    button = tk.Button(top, text="Tamam", command=top.destroy)
    button.pack(pady=10)


def manage_stock():
    top = tk.Toplevel()
    top.title("Stok Yönetimi")
    top.geometry("800x600")

    main_frame = tk.Frame(top)
    main_frame.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(main_frame)
    scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    headers = ["Ürün", "Stok Durumu", "Durum"]
    for i, header in enumerate(headers):
        header_label = tk.Label(scrollable_frame, text=header, font=("Arial", 12, "bold"), bg="#f0f0f0",
                                width=20 if i == 0 else 15, relief=tk.RIDGE, padx=10, pady=5)
        header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")

    def update_stock(product, is_active):
        product_stock[product] = is_active
        status_labels[product].config(text="Stokta Var" if is_active else "Stok Yok",
                                      fg="green" if is_active else "red")
        broadcast_stock()
        save_stock()

    def broadcast_stock_update():
        broadcast_stock()

    status_labels = {}
    for idx, (product, is_active) in enumerate(sorted(product_stock.items()), 1):
        tk.Label(scrollable_frame, text=product, font=("Arial", 11), anchor="w", padx=10).grid(row=idx, column=0, pady=3, sticky="w")
        button_frame = tk.Frame(scrollable_frame)
        button_frame.grid(row=idx, column=1, pady=3)
        var_btn = tk.Button(button_frame, text="✓", width=3, bg="green" if is_active else "lightgray", fg="white",
                            font=("Arial", 10, "bold"), command=lambda p=product: update_stock(p, True))
        var_btn.pack(side=tk.LEFT, padx=2)
        yok_btn = tk.Button(button_frame, text="✗", width=3, bg="red" if not is_active else "lightgray", fg="white",
                            font=("Arial", 10, "bold"), command=lambda p=product: update_stock(p, False))
        yok_btn.pack(side=tk.LEFT, padx=2)
        status_label = tk.Label(scrollable_frame, text="Stokta Var" if is_active else "Stok Yok",
                                fg="green" if is_active else "red", font=("Arial", 11, "bold"))
        status_label.grid(row=idx, column=2, pady=3)
        status_labels[product] = status_label

    close_btn = tk.Button(top, text="Kapat", command=top.destroy, font=("Arial", 11), bg="#f0f0f0", width=15, height=1)
    close_btn.pack(pady=15)

    scrollable_frame.grid_columnconfigure(0, weight=2)
    scrollable_frame.grid_columnconfigure(1, weight=1)
    scrollable_frame.grid_columnconfigure(2, weight=1)
    canvas.pack(side="left", fill="both", expand=True, padx=5)
    scrollbar.pack(side="right", fill="y")


def load_computers():
    global computer_names, computer_colors, computer_orders
    try:
        with open(COMPUTERS_FILE, 'r', encoding='utf-8') as f:
            computer_names = json.load(f)
        print("Bilgisayar listesi başarıyla yüklendi")
        computer_orders = {name: [] for name in computer_names}
        try:
            with open(COLORS_FILE, 'r', encoding='utf-8') as f:
                computer_colors = json.load(f)
        except FileNotFoundError:
            import random
            computer_colors = {}
            for name in computer_names:
                color = "#{:06x}".format(random.randint(0, 0xFFFFFF))
                computer_colors[name] = color
            save_colors()
    except FileNotFoundError:
        computer_names = [
            "-100- ÖZEL KALEM -100-",
            "-101- SEKRETER -101-",
            "-103- EVRAK KAYIT/SANTRAL -103-",
            "-104- SPOR FAALİYETLERİ ŞUBE MD. -104-",
            "-106- DESTEK HİZMETLER -106-",
            "-107- GÜVENLİK -107-",
            "-108- İŞLETMELER BİRİMİ -108-",
            "-109- PERSONEL ŞUBE BİRİMİ -109-",
            "-110- MUHASEBE -110-",
            "-111- PERSONEL ŞUBE BİRİMİ -111-",
            "-112- SPOR KULÜPLERİ -112-",
            "-113- BİLGİ İŞLEM -113-",
            "-114- SİCİL LİSANS -114-",
            "-115- MÜHENDİSLER -115-",
            "-116- DESTEK HİZMET ARAÇLAR -116-",
            "-117- ÇAY OCAĞI (1.2.3.KAT) -117-",
            "-118- SİVİL SAVUNMA -118-",
            "-119- PERSONEL ŞUBE BİRİMİ -119-",
            "-120- PERSONEL ŞUBE MD. -120-",
            "-121- MALİ İŞLER ŞUBE MD. -121-",
            "-122- ÇAY OCAĞI (4.5.KAT ) -122-",
            "-123- SATIN ALMA ŞUBE MD. -123-",
            "-125- DESTEK HİZ. ŞUBE MD -125-",
            "-126- GENÇLİK FAALİYETLERİ ŞUBE MD. -126-",
            "-127- EĞİTİM ŞUBE BİRİMİ -127-",
            "-128- EĞİTİM ŞUBE MD. -128-",
            "-129- ÖZEL YURTLAR -129-",
            "-130- YETENEK TARAMASI -130-",
            "-131- SPOR TESİSLERİ ŞUBE MD. -131-",
            "-132- ÖZEL BARINMA ŞUBE MD. -132-",
            "-133- ÖZEL SPOR TESİSLERİ -133-",
            "-134- YATIRIM İNŞAAT ŞUBE MD. -134-",
            "-135- SPOR TAHAKKUK -135-",
            "-136- ÖĞRENCİ İŞLERİ -136-",
            "-137- SPOR DEĞ.VE TAKİP -137-",
            "-138- HUKUK BİRİMİ MEMUR -138-",
            "-139- DESTEK HİZMETLER -139-",
            "-140- İŞLETMELER ŞB.MD. -140-",
            "-141- BASIN BİRİMİ -141-",
            "-142- GENÇLİK FAALİYETLERİ -142-",
            "-143- İHALE VE SATINALMA -143-",
            "-144- YATIRIM İNŞAAT -144-",
            "-145- SPOR SERVİSİ -145-",
            "-146- AVUKAT -146-",
            "-147- FUTBOL ÖDEMELERİ -147-",
        ]
        save_computers()
    except Exception as e:
        print(f"Bilgisayar listesi yüklenirken hata: {e}")


def save_computers():
    try:
        with open(COMPUTERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(computer_names, f, indent=4, ensure_ascii=False)
        print("Bilgisayar listesi başarıyla kaydedildi")
    except Exception as e:
        print(f"Bilgisayar listesi kaydedilirken hata: {e}")


def save_colors():
    try:
        with open(COLORS_FILE, 'w', encoding='utf-8') as f:
            json.dump(computer_colors, f, indent=4, ensure_ascii=False)
        print("Bilgisayar renkleri başarıyla kaydedildi")
    except Exception as e:
        print(f"Bilgisayar renkleri kaydedilirken hata: {e}")


def admin_panel():
    top = tk.Toplevel()
    top.title("Admin Paneli")
    tk.Button(top, text="Bilgisayar/Kişi Yönetimi", command=manage_computers).grid(row=0, column=0, padx=10, pady=10)
    tk.Button(top, text="Fiyat Yönetimi", command=manage_prices).grid(row=0, column=1, padx=10, pady=10)
    tk.Button(top, text="Yazı Boyutları", command=manage_fonts).grid(row=0, column=3, padx=10, pady=10)
    tk.Button(top, text="Menü (Diğer İçecekler)", command=manage_menu).grid(row=0, column=2, padx=10, pady=10)
    # Bilgisayar/Kişi Yönetimi özelliği devre dışı (fonksiyon tanımlı değil)
    # tk.Button(top, text="Bilgisayar/Kişi Yönetimi", command=manage_computers).grid(row=0, column=2, padx=10, pady=10)
    tk.Button(top, text="Sunucu Yeniden Başlat", command=restart_server).grid(row=0, column=4, padx=10, pady=10)


def restart_server():
    root.destroy()
    server_socket.close()
    time.sleep(1)
    main()


 


def get_order_count(server_ip):
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((server_ip, SERVER_PORT))
        client_socket.send("GET_ORDER_COUNT".encode())
        response = client_socket.recv(4096).decode()
        client_socket.close()
        if response.startswith(("ORDER_COUNT:", "UPDATE_ORDER_COUNT:")):
            count = int(response.split(":")[1])
            return count
    except Exception as e:
        print(f"Error getting order count: {e}")
    return None


 


def remove_order(order_container):
    global active_order_count, active_orders
    order_time = None
    for widget in order_container.winfo_children():
        if isinstance(widget, tk.Label) and ":" in widget.cget("text"):
            order_time = widget.cget("text")
            break
    if order_time and order_time in active_orders:
        del active_orders[order_time]
    order_container.destroy()
    active_order_count = len(active_orders)
    reorganize_orders()


def reorganize_orders():
    orders_widgets = order_frame.winfo_children()
    for i, order in enumerate(orders_widgets):
        row = i // 4
        column = i % 4
        order.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")


def start_server(server_ip):
    global server_socket
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((server_ip, SERVER_PORT))
        server_socket.listen(5)
        print(f"Sunucu başlatıldı ve bağlantılar bekleniyor... IP: {server_ip}")
        accept_thread = threading.Thread(target=accept_connections)
        accept_thread.daemon = True
        accept_thread.start()
        def on_close():
            global root
            if messagebox.askokcancel("Çıkış", "Uygulamadan çıkmak istediğinizden emin misiniz?"):
                try:
                    root.destroy()
                except Exception:
                    pass
                try:
                    server_socket.close()
                except Exception:
                    pass
        
        root_and_frame = gui_create_gui(show_last_4_orders, manage_stock, admin_panel, manage_note, on_close)
        # gui_create_gui returns (root, order_frame)
        globals()['root'], globals()['order_frame'] = root_and_frame
        root.mainloop()
    except OSError as e:
        messagebox.showerror("Hata", f"Sunucu başlatılamadı: {e}")


def accept_connections():
    while True:
        client_socket, client_address = server_socket.accept()
        print(f"Bağlantı kabul edildi: {client_address}")
        threading.Thread(target=handle_client, args=(client_socket,), daemon=True).start()


def handle_client(client_socket):
    client_address = client_socket.getpeername()
    client_name = None
    try:
        data = client_socket.recv(4096).decode('utf-8')
        if not data:
            return
        print(f"Alınan veri: {data}")
        if data == "PING":
            client_socket.send("PONG".encode())
            return
        if data == "GET_COMPUTER_LIST":
            try:
                if cache.get('computers') and (time.time() - cache['last_update']) < CACHE_TIMEOUT:
                    response = cache['computers']
                else:
                    response = json.dumps(computer_names, ensure_ascii=False)
                    cache['computers'] = response
                    cache['last_update'] = time.time()
                client_socket.send(response.encode('utf-8'))
            except Exception as e:
                print(f"Bilgisayar listesi gönderilirken hata: {e}")
                client_socket.send("ERROR".encode('utf-8'))
        elif data == "GET_PRICES":
            prices_str = json.dumps(product_prices, ensure_ascii=False)
            client_socket.send(prices_str.encode('utf-8'))
            return
        elif data == "GET_MENU":
            try:
                menu_payload = json.dumps({'other_drinks': other_drinks}, ensure_ascii=False)
                client_socket.send(menu_payload.encode('utf-8'))
            except Exception:
                client_socket.send("{}".encode('utf-8'))
            return
        elif data == "GET_STOCK":
            stock_str = json.dumps(product_stock, ensure_ascii=False)
            client_socket.send(stock_str.encode('utf-8'))
            return
        elif data == "GET_SERVER_NOTE":
            try:
                client_socket.send(note_content.encode())
            except Exception as e:
                print(f"Sunucu notu gönderilirken hata: {e}")
        elif data.startswith("CHECK_STOCK"):
            try:
                items = data.split(":")[1].split(",")
                out_of_stock_items = [item for item in items if not product_stock.get(item, True)]
                response = "IN_STOCK" if not out_of_stock_items else f"OUT_OF_STOCK:{','.join(out_of_stock_items)}"
                client_socket.send(response.encode())
            except Exception as e:
                print(f"Stok kontrolü yapılırken hata: {e}")
                client_socket.send("ERROR".encode())
        elif data.startswith("RECONNECT"):
            try:
                client_name = data.split(":")[1]
                if client_name not in computer_names:
                    print(f"Geçersiz client name (reconnect): {client_name}")
                    print(f"Geçerli isimler: {computer_names}")
                    return
                client_sockets[client_name] = client_socket
                client_socket.send("RECONNECT_OK".encode())
                prices_str = json.dumps(product_prices, ensure_ascii=False)
                client_socket.send(f"UPDATE_PRICES:{prices_str}".encode('utf-8'))
                stock_str = json.dumps(product_stock, ensure_ascii=False)
                client_socket.send(f"UPDATE_STOCK:{stock_str}".encode('utf-8'))
                menu_payload = json.dumps({'other_drinks': other_drinks, 'oralet_flavors': oralet_flavors}, ensure_ascii=False)
                client_socket.send(f"UPDATE_MENU:{menu_payload}".encode('utf-8'))
                if note_content:
                    client_socket.send(f"UPDATE_NOTE:{note_content}".encode('utf-8'))
                print(f"İstemci yeniden bağlandı: {client_name}")
            except Exception as e:
                print(f"Yeniden bağlanma hatası: {e}")
        elif data.startswith("LISTEN"):
            try:
                client_name = data.split(":")[1]
                if client_name not in computer_names:
                    print(f"Geçersiz client name (listen): {client_name}")
                    print(f"Geçerli isimler: {computer_names}")
                    return
                client_sockets[client_name] = client_socket
                print(f"Yeni istemci bağlandı: {client_name}")
                prices_str = json.dumps(product_prices, ensure_ascii=False)
                client_socket.send(f"UPDATE_PRICES:{prices_str}".encode('utf-8'))
                stock_str = json.dumps(product_stock, ensure_ascii=False)
                client_socket.send(f"UPDATE_STOCK:{stock_str}".encode('utf-8'))
                menu_payload = json.dumps({'other_drinks': other_drinks, 'oralet_flavors': oralet_flavors}, ensure_ascii=False)
                client_socket.send(f"UPDATE_MENU:{menu_payload}".encode('utf-8'))
                if note_content:
                    client_socket.send(f"UPDATE_NOTE:{note_content}".encode('utf-8'))
                while True:
                    try:
                        client_socket.settimeout(1.0)
                        data = client_socket.recv(4096).decode('utf-8')
                        if not data:
                            break
                        if data == "PING":
                            client_socket.send("PONG".encode())
                    except socket.timeout:
                        continue
                    except Exception:
                        break
            except Exception as e:
                print(f"Dinleme modunda hata: {e}")
        elif ":" in data:
            try:
                parts = data.split(":", 3)
                if len(parts) != 4:
                    print(f"Hatalı veri formatı: {data}")
                    return
                client_name, order, note, total_price = parts
                if client_name not in computer_names:
                    print(f"Uyarı: Gelen client name: '{client_name}'")
                    print(f"Beklenen formatlardan biri: {computer_names}")
                    return
                order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                log_order_created(order_time, client_name, order, note, total_price)
                save_order(order_time, client_name, order, note)
                try:
                    # orders deque'a kısa metin ekle (hızlı geçmiş için)
                    summary = f"{order_time} - {client_name}\n{order}\nNot: {note}\nToplam: {total_price}"
                    orders.append(summary)
                except Exception:
                    pass
                root.after(0, lambda: gui_display_order(
                    root,
                    order_frame,
                    fonts,
                    computer_colors,
                    order_time,
                    client_name,
                    order,
                    note,
                    total_price,
                    log_order_update,
                    send_status_to_client,
                    remove_order,
                    SOUND_FILE,
                ))
            except Exception as e:
                print(f"Sipariş işlenirken hata: {e}")
                import traceback
                traceback.print_exc()
    except Exception as e:
        print(f"Client handler'da genel hata: {e}")
    finally:
        try:
            if client_name and client_name in client_sockets:
                del client_sockets[client_name]
                print(f"İstemci bağlantısı sonlandırıldı: {client_name}")
            if not client_socket._closed:
                client_socket.close()
        except:
            pass


def send_status_to_client(client_name, status):
    if client_name in client_sockets:
        try:
            client_socket = client_sockets[client_name]
            print(f"Gönderilen durum mesajı: {status} -> {client_name}")
            client_socket.send(status.encode('utf-8'))
            return True
        except Exception as e:
            print(f"Durum mesajı gönderilirken hata: {e}")
            if client_name in client_sockets:
                del client_sockets[client_name]
            return False
    else:
        print(f"Client soketi bulunamadı: {client_name}")
        return False


 


"""Excel için kullanılan kuyruk ve toplu kaydetme kaldırıldı."""


def manage_note():
    global note_content

    def save_note():
        global note_content
        note_content = note_text.get("1.0", tk.END).strip()
        try:
            write_server_note(note_content)
        except Exception as e:
            print(f"Not yazılırken hata: {e}")
        messagebox.showinfo("Bilgi", "Not kaydedildi.")
        top.destroy()

    top = tk.Toplevel()
    top.title("Not Yönetimi")
    top.geometry("400x300")

    note_text = tk.Text(top, height=10, width=50)
    note_text.pack(pady=10)
    note_text.insert(tk.END, note_content)

    save_button = tk.Button(top, text="Kaydet", command=save_note)
    save_button.pack(pady=10)


def read_note_from_disk():
    global note_content
    note_content = read_server_note()


"""Excel not okuma kaldırıldı."""


def disable_sleep_mode():
    try:
        subprocess.run(['powercfg', '-change', '-standby-timeout-ac', '0'], check=True)
        subprocess.run(['powercfg', '-change', '-standby-timeout-dc', '0'], check=True)
        subprocess.run(['powercfg', '-change', '-monitor-timeout-ac', '0'], check=True)
        subprocess.run(['powercfg', '-change', '-monitor-timeout-dc', '0'], check=True)
        ES_CONTINUOUS = 0x80000000
        ES_SYSTEM_REQUIRED = 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
        print("Uyku modu başarıyla devre dışı bırakıldı.")
        return True
    except Exception as e:
        print(f"Uyku modu devre dışı bırakılırken hata oluştu: {e}")
        messagebox.showerror("Hata", f"Uyku modu devre dışı bırakılamadı: {e}")
        return False


def main():
    load_prices()
    load_stock()
    load_menu()
    load_flavors()
    load_computers()
    fonts.load_font_settings()
    global note_content
    default_ip = '192.168.1.107'
    server_ip = simpledialog.askstring("IP Değiştir", "Yeni IP adresini girin:", initialvalue=default_ip)
    if server_ip:
        read_note_from_disk()
        disable_sleep_mode()
        start_server(server_ip)
    else:
        messagebox.showinfo("Bilgi", "IP adresi girilmedi. Sunucu başlatılamadı.")


if __name__ == "__main__":
    main()


