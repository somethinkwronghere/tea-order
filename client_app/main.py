import socket
import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import time
import os
import json
from collections import deque
from datetime import datetime

from .config import (
    INSTALL_DIR as CFG_INSTALL_DIR,
    DEFAULT_SERVER_IP as CFG_DEFAULT_SERVER_IP,
    SERVER_PORT as CFG_SERVER_PORT,
    PRICES_FILE_NAME as CFG_PRICES_FILE_NAME,
    USER_CONFIG_FILE_NAME as CFG_USER_CONFIG_FILE_NAME,
    ORDER_LOG_FILE_NAME as CFG_ORDER_LOG_FILE_NAME,
    FREQUENT_ORDERS_FILE_NAME as CFG_FREQUENT_ORDERS_FILE_NAME,
    USER_PASSWORD as CFG_USER_PASSWORD,
    ADMIN_PASSWORD as CFG_ADMIN_PASSWORD,
    REFRESH_RATE_MS as CFG_REFRESH_RATE,
    MAX_RETRY_COUNT as CFG_MAX_RETRY_COUNT,
    RECONNECT_DELAY_S as CFG_RECONNECT_DELAY,
)

from .files import ensure_install_tree, ensure_client_order_log, append_client_order_event
from .user_config import load_user_config as load_user_cfg_file, save_user_config as save_user_cfg_file
from . import gui


default_server_ip = CFG_DEFAULT_SERVER_IP
SERVER_PORT = CFG_SERVER_PORT
CLIENT_NAME = None
USER_PASSWORD = CFG_USER_PASSWORD
ADMIN_PASSWORD = CFG_ADMIN_PASSWORD

REFRESH_RATE = CFG_REFRESH_RATE
MAX_RETRY_COUNT = CFG_MAX_RETRY_COUNT
RECONNECT_DELAY = CFG_RECONNECT_DELAY

cache = {
    'prices': None,
    'last_orders': deque(maxlen=4),
    'stock_status': {},
    'last_update': 0
}

# Varsayılan "Diğer İçecekler" listesi (sunucu güncellemezse yedek olarak kullanılır)
other_drinks = [
    "Meyveli Madensuyu",
    "Madensuyu",
    "Sıcak Su",
    "Su",
    "Kış Çayı",
    "Ihlamur",
    "Büyük Ihlamur",
]

# Varsayılan Oralet aromaları (sunucu güncellemezse yedek)
oralet_flavors = [
    "portakal",
    "kuşburnu",
    "elma",
    "kiwi",
    "karadut",
    "atom",
]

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

last_send_time = 0
cooldown_time = 1

server_note = ""
frequent_orders = {}


def _paths(install_dir):
    prices = os.path.join(install_dir, CFG_PRICES_FILE_NAME)
    user_cfg = os.path.join(install_dir, CFG_USER_CONFIG_FILE_NAME)
    order_log = os.path.join(install_dir, CFG_ORDER_LOG_FILE_NAME)
    frequent = os.path.join(install_dir, CFG_FREQUENT_ORDERS_FILE_NAME)
    return prices, user_cfg, order_log, frequent


def setup_storage():
    install_dir = CFG_INSTALL_DIR
    if not os.path.exists(install_dir):
        try:
            os.makedirs(install_dir)
            print(f"Kurulum klasörü oluşturuldu: {install_dir}")
        except Exception as e:
            print(f"Klasör oluşturma hatası: {e}")
            install_dir = os.path.dirname(os.path.abspath(__file__))
    PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file = _paths(install_dir)
    ensure_install_tree(install_dir, {
        PRICES_FILE: product_prices,
        frequent_orders_file: {},
        USER_CONFIG_FILE: {"user_name": None},
    })
    ensure_client_order_log(order_log_file)
    return PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file


def load_user_config(USER_CONFIG_FILE):
    global CLIENT_NAME
    user = load_user_cfg_file(USER_CONFIG_FILE)
    CLIENT_NAME = user
    return bool(CLIENT_NAME)


def save_user_config(USER_CONFIG_FILE, user_name):
    global CLIENT_NAME
    ok = save_user_cfg_file(USER_CONFIG_FILE, user_name)
    if ok:
        CLIENT_NAME = user_name
    return ok


def get_computer_list(server_ip):
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((server_ip, SERVER_PORT))
        client_socket.send("GET_COMPUTER_LIST".encode())
        response = client_socket.recv(4096).decode()
        client_socket.close()
        return json.loads(response)
    except Exception as e:
        print(f"Bilgisayar listesi alınırken hata: {e}")
        return None


def show_user_selection(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file, first_time=False):
    if not first_time and not verify_admin_password():
        return
    selection_window = tk.Toplevel()
    selection_window.title("Kullanıcı Seçimi")
    selection_window.geometry("400x500")
    screen_width = selection_window.winfo_screenwidth()
    screen_height = selection_window.winfo_screenheight()
    x = (screen_width - 400) // 2
    y = (screen_height - 500) // 2
    selection_window.geometry(f"400x500+{x}+{y}")
    selection_window.transient(gui.root)
    selection_window.grab_set()
    tk.Label(selection_window, text="Lütfen kullanıcınızı seçin:", font=("Arial", 14, "bold")).pack(pady=20)
    computers = get_computer_list(default_server_ip)
    if not computers:
        tk.Label(selection_window, text="Bilgisayar listesi alınamadı!", font=("Arial", 12), fg="red").pack(pady=10)
        return
    frame = tk.Frame(selection_window)
    frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Arial", 12))
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.config(command=listbox.yview)
    for computer in sorted(computers):
        listbox.insert(tk.END, computer)
    def select_user():
        selection = listbox.curselection()
        if selection:
            selected_user = listbox.get(selection[0])
            if save_user_config(USER_CONFIG_FILE, selected_user):
                selection_window.destroy()
                update_user_label()
                gui.root.title(f"Sipariş Uygulaması - {selected_user}          Version 1.1           made by:bbt")
                messagebox.showinfo("Başarılı", f"Kullanıcı seçimi kaydedildi: {selected_user}")
            else:
                messagebox.showerror("Hata", "Kullanıcı seçimi kaydedilemedi!")
        else:
            messagebox.showwarning("Uyarı", "Lütfen bir kullanıcı seçin!")
    listbox.bind('<Double-Button-1>', lambda e: select_user())
    tk.Button(selection_window, text="Seç", command=select_user, font=("Arial", 12)).pack(pady=20)


def update_user_label():
    if getattr(gui, 'user_label', None) and CLIENT_NAME:
        gui.user_label.config(text=f"Kullanıcı: {CLIENT_NAME}")


def verify_user_password():
    password = simpledialog.askstring("Şifre", "Lütfen kullanıcı şifresini girin:", show='*')
    if password == USER_PASSWORD:
        return True
    else:
        messagebox.showerror("Hata", "Yanlış kullanıcı şifresi!")
        return False


def verify_admin_password():
    password = simpledialog.askstring("Şifre", "Lütfen yönetici şifresini girin:", show='*')
    if password == ADMIN_PASSWORD:
        return True
    else:
        messagebox.showerror("Hata", "Yanlış yönetici şifresi!")
        return False


cart_items = {}


def update_cart(item_type, quantity=1):
    try:
        if item_type in cart_items:
            cart_items[item_type]["quantity"] += quantity
        else:
            if item_type not in product_prices:
                print(f"Hata: {item_type} için fiyat bulunamadı!")
                return
            cart_items[item_type] = {"price": product_prices[item_type], "quantity": quantity}
        update_total_price()
    except Exception as e:
        print(f"Hata oluştu: {e}, Ürün: {item_type}")
        messagebox.showerror("Hata", f"Ürün eklenirken bir hata oluştu: {item_type}")


def update_total_price():
    total = sum(item["price"] * item["quantity"] for item in cart_items.values())
    gui.total_price_var.set(f"{total:.2f} ₺")
    display_cart()


def display_cart():
    # Mevcut seçimleri koru
    try:
        selected_texts = [gui.cart.get(i) for i in gui.cart.curselection()]
    except Exception:
        selected_texts = []
    gui.cart.delete(0, tk.END)
    for item_type, item_info in cart_items.items():
        line = f"{item_info['quantity']} x {item_type}"
        gui.cart.insert(tk.END, line)
    # Seçimleri geri yükle
    if selected_texts:
        for idx in range(gui.cart.size()):
            if gui.cart.get(idx) in selected_texts:
                gui.cart.selection_set(idx)


def delete_from_cart():
    try:
        selected_items = gui.cart.curselection()
        if not selected_items:
            return
        item = gui.cart.get(selected_items[0])
        if ' x ' not in item:
            return
        item_type = item.split(' x ', 1)[1].strip()
        if item_type in cart_items:
            del cart_items[item_type]
            display_cart()
            update_total_price()
    except Exception as e:
        print(f"Sepetten öğe silinirken hata: {e}")


def clear_all_items():
    cart_items.clear()
    display_cart()
    update_total_price()
    messagebox.showinfo("Bilgi", "Tüm öğeler sepetten silindi.")


def send(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file):
    if not cart_items:
        messagebox.showerror("Hata", "Sepetiniz boş. Lütfen sipariş vermeden önce ürün ekleyin.")
        return
    items_to_check = list(cart_items.keys())
    stock_response = check_stock(items_to_check, default_server_ip)
    if stock_response == "ERROR":
        return
    elif stock_response.startswith("OUT_OF_STOCK"):
        out_of_stock_items = stock_response.split(":")[1].split(",")
        messagebox.showerror("Hata", f"Aşağıdaki ürünler stokta yok: {', '.join(out_of_stock_items)}. Lütfen sepetten çıkarın veya stok durumunu güncelleyin.")
        return
    order = "\n".join([f"{item_info['quantity']} x {item_type}" for item_type, item_info in cart_items.items()])
    note = gui.note_text.get('1.0', 'end-1c')
    total_length = len(note)
    if total_length > 120:
        messagebox.showerror("Hata", "Sipariş ve not toplamda 120 karakteri geçemez.")
        return
    if note.count('\n') > 2:
        messagebox.showerror("Hata", "Not en fazla 3 satır olabilir.")
        return
    total_price = gui.total_price_var.get()
    if send_order(order, note, total_price, default_server_ip):
        order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_order_to_log(order_log_file, order_time, order, note, total_price)
        messagebox.showinfo("Başarılı", "Siparişiniz başarıyla gönderildi!")
        cart_items.clear()
        display_cart()
        update_total_price()
        gui.note_text.delete('1.0', tk.END)
        update_char_count()


def send_order(order, note, total_price, server_ip):
    global last_send_time
    current_time = time.time()
    if current_time - last_send_time < cooldown_time:
        remaining_time = int(cooldown_time - (current_time - last_send_time))
        messagebox.showerror("Hata", f"Lütfen {remaining_time} saniye bekleyin.")
        return False
    for retry in range(MAX_RETRY_COUNT):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.settimeout(5)
                client_socket.connect((server_ip, SERVER_PORT))
                message = f"{CLIENT_NAME}:{order}:{note}:{total_price}".encode()
                client_socket.send(message)
                last_send_time = current_time
                return True
        except Exception as e:
            if retry == MAX_RETRY_COUNT - 1:
                messagebox.showerror("Hata", "Sipariş gönderilemedi!")
                return False
            time.sleep(1)
    return False


def check_stock(items, server_ip):
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((server_ip, SERVER_PORT))
        client_socket.send(f"CHECK_STOCK:{','.join(items)}".encode())
        response = client_socket.recv(4096).decode()
        client_socket.close()
        return response
    except Exception as e:
        print(f"Error: {e}")
        messagebox.showerror("Hata", "Stok durumu kontrol edilemedi.Server kapalı olabilir .Lütfen daha sonra tekrar deneyin.")
        return "ERROR"


def listen_for_server_messages(server_ip):
    reconnect_count = 0
    buffer = ""
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.settimeout(5)
                client_socket.connect((server_ip, SERVER_PORT))
                client_socket.send(f"LISTEN:{CLIENT_NAME}".encode())
                print(f"Sunucuya bağlanıldı: {server_ip}")
                while True:
                    try:
                        data = client_socket.recv(4096).decode()
                        if not data:
                            print("Sunucudan boş veri alındı, yeniden bağlanılıyor...")
                            break
                        buffer += data
                        while "UPDATE_" in buffer:
                            message_end = buffer.find("UPDATE_", buffer.find("UPDATE_") + 1)
                            if message_end == -1:
                                message_end = len(buffer)
                            message = buffer[:message_end]
                            buffer = buffer[message_end:]
                            print(f"Sunucudan gelen veri: {message}")
                            gui.root.after(0, lambda m=message: process_server_message(m))
                    except socket.timeout:
                        continue
                    except Exception as e:
                        print(f"Veri alınırken hata: {e}")
                        break
        except Exception as e:
            print(f"Sunucu bağlantısı kesildi: {e}")
            reconnect_count += 1
            if reconnect_count > MAX_RETRY_COUNT:
                time.sleep(RECONNECT_DELAY)
                reconnect_count = 0
            continue


def handle_price_update(prices_str):
    global product_prices
    try:
        new_prices = json.loads(prices_str.strip())
        product_prices = new_prices
        print("Yeni fiyatlar yüklendi:", product_prices)
        update_total_price()
    except Exception as e:
        print(f"Fiyat güncellemesi işlenirken hata: {e}")
        print(f"Gelen fiyat verisi: {prices_str}")


def handle_note_update(note):
    global server_note
    server_note = note
    messagebox.showinfo("Bilgi", "Sunucu notu güncellendi!")


def handle_menu_update(menu_str):
    global other_drinks, oralet_flavors
    try:
        data = json.loads(menu_str.strip())
        if isinstance(data, dict):
            if isinstance(data.get('other_drinks'), list):
                other_drinks = data['other_drinks']
                # Diğer içecekler butonlarını yeniden oluştur (modern tasarımla)
                rebuild_other_drinks_menu()
            if isinstance(data.get('oralet_flavors'), list):
                oralet_flavors = data['oralet_flavors']
                # Oralet butonlarını yeniden oluştur
                rebuild_oralet_menu()
    except Exception as e:
        print(f"Menü güncellemesi işlenirken hata: {e}")


def rebuild_other_drinks_menu():
    """Diğer içecekler menüsünü modern tasarımla yeniden oluşturur"""
    try:
        if getattr(gui, 'other_scrollable_frame', None) is None:
            return
        
        # Eski butonları temizle
        for child in gui.other_scrollable_frame.winfo_children():
            child.destroy()
        
        # Yeni butonları modern tasarımla ekle
        for drink in other_drinks:
            btn = gui.create_styled_button(
                gui.other_scrollable_frame,
                drink,
                lambda d=drink: update_cart(d),
                'light',
                width=18
            )
            btn.pack(pady=2, fill='x')
    except Exception as e:
        print(f"Diğer içecekler menüsü yeniden oluşturulurken hata: {e}")


def rebuild_oralet_menu():
    """Oralet OptionMenu'yu mevcut aromalarla yeniden oluşturur"""
    try:
        if getattr(gui, 'oralet_frame', None) is None:
            return
        
        # Eski menüyü kaldır
        if getattr(gui, 'oralet_option_menu', None) is not None:
            gui.oralet_option_menu.destroy()
        
        # Yeni menüyü oluştur
        if getattr(gui, 'oralet_type_var', None) is None:
            gui.oralet_type_var = tk.StringVar(value=oralet_flavors[0] if oralet_flavors else "")
        else:
            if oralet_flavors and gui.oralet_type_var.get() not in oralet_flavors:
                gui.oralet_type_var.set(oralet_flavors[0])
        
        # Oralet content frame'i bul
        oralet_content = None
        for child in gui.oralet_frame.winfo_children():
            if isinstance(child, tk.Frame):
                oralet_content = child
                break
        
        if oralet_content:
            gui.oralet_option_menu = gui.create_option_menu(oralet_content, gui.oralet_type_var, *oralet_flavors)
            gui.oralet_option_menu.pack(pady=8)
    except Exception as e:
        print(f"Oralet menüsü yeniden oluşturulurken hata: {e}")


def change_server_ip():
    global default_server_ip
    new_ip = simpledialog.askstring("IP Değiştir", "Yeni IP adresini girin:", initialvalue=default_server_ip)
    if new_ip:
        default_server_ip = new_ip
        messagebox.showinfo("Bilgi", f"Sunucu IP adresi {new_ip} olarak güncellendi.")


def process_server_message(data):
    print(f"İşlenen mesaj: {data}")
    try:
        messages = data.split("UPDATE_")
        for message in messages:
            if not message:
                continue
            # Sunucudan bazen birden fazla UPDATE_* mesajı tek pakette gelebiliyor.
            # split sonrası önek kaybolduğu için yeniden ekle.
            if message.startswith(("PRICES:", "STOCK:", "MENU:", "NOTE:")):
                message = "UPDATE_" + message
            if message.startswith("UPDATE_PRICES:"):
                prices_str = message.split(":", 1)[1]
                handle_price_update(prices_str)
            elif message.startswith("UPDATE_STOCK:"):
                stock_str = message.split(":", 1)[1]
                try:
                    stock_data = json.loads(stock_str)
                    update_stock_status(stock_data)
                except json.JSONDecodeError as e:
                    print(f"Stok verisi JSON dönüşüm hatası: {e}")
            elif message == "DELIVERED":
                gui.root.after(0, lambda: messagebox.showinfo("Sipariş Durumu", "Siparişiniz teslim edildi!"))
            elif message.startswith("CANCELED"):
                reason = message.split(":", 1)[1] if ":" in message else "Bilinmeyen neden"
                gui.root.after(0, lambda: messagebox.showwarning("Sipariş İptali", f"Siparişiniz iptal edildi. İptal nedeni: {reason}"))
            elif message.startswith("UPDATE_NOTE:"):
                note = message.split(":", 1)[1]
                gui.root.after(0, lambda n=note: handle_note_update(n))
            elif message.startswith("UPDATE_MENU:"):
                payload = message.split(":", 1)[1]
                gui.root.after(0, lambda p=payload: handle_menu_update(p))
            else:
                print(f"Bilinmeyen mesaj türü: {message}")
    except Exception as e:
        print(f"Mesaj işlenirken hata: {e}")
        import traceback
        traceback.print_exc()


def update_char_count(event=None):
    note = gui.note_text.get('1.0', 'end-1c')
    total_length = len(note)
    gui.char_count_label.config(text=f"Karakter: {total_length}/120")
    if total_length > 120:
        gui.note_text.config(bg="pink")
    else:
        gui.note_text.config(bg="white")
    lines = note.split('\n')
    if len(lines) > 3:
        gui.note_text.delete('3.0', tk.END)


def update_stock_status(stock_data):
    global product_stock
    product_stock = stock_data


 


def update_button_state(button, product, is_active):
    if is_active:
        button.config(state=tk.NORMAL, bg="lightblue")
    else:
        button.config(state=tk.DISABLED, bg="gray")


def show_last_4_orders(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file):
    try:
        last_4 = []
        with open(order_log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for line in reversed(lines):
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if ev.get('type') == 'ORDER_CREATED':
                last_4.append(ev)
                if len(last_4) == 4:
                    break
        last_4.reverse()
        orders_text = "\n\n".join([
            f"{ev.get('order_time','')} - Sipariş: {ev.get('order','')} - Not: {ev.get('note','')} - Fiyat: {ev.get('total_price','')}"
            for ev in last_4
        ])

        top = tk.Toplevel(gui.root)
        top.title("Son 4 Sipariş")

        message = tk.Message(top, text=orders_text, width=600, font=("Arial", 12))
        message.pack(padx=20, pady=20)

        button = tk.Button(top, text="Tamam", command=top.destroy)
        button.pack(pady=10)
    except Exception as e:
        messagebox.showerror("Hata", f"Son siparişler yüklenirken hata oluştu: {e}")


def add_frequent_order(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file):
    if not cart_items:
        messagebox.showerror("Hata", "Sepet boş. Lütfen önce bir sipariş oluşturun.")
        return

    name = simpledialog.askstring("Sık Sipariş Ekle", "Bu sık sipariş için bir isim girin:")
    if name:
        frequent_orders[name] = {
            'items': {item: info['quantity'] for item, info in cart_items.items()},
            'note': gui.note_text.get('1.0', tk.END).strip()
        }
        save_frequent_orders(frequent_orders_file)
        messagebox.showinfo("Bilgi", f"'{name}' sık siparişlere eklendi.")


def save_frequent_orders(frequent_orders_file):
    try:
        with open(frequent_orders_file, 'w', encoding='utf-8') as f:
            json.dump(frequent_orders, f, ensure_ascii=False, indent=4)
        print(f"Sık siparişler kaydedildi: {frequent_orders_file}")
    except Exception as e:
        print(f"Sık siparişler kaydedilirken hata: {e}")
        messagebox.showerror("Hata", f"Sık siparişler kaydedilirken bir hata oluştu: {e}")


def show_frequent_orders(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file):
    top = tk.Toplevel(gui.root)
    top.title("Sık Siparişler")
    top.geometry("400x300")

    listbox = tk.Listbox(top, font=("Arial", 12))
    listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    for name in frequent_orders:
        listbox.insert(tk.END, name)

    def load_selected_order():
        selection = listbox.curselection()
        if selection:
            name = listbox.get(selection[0])
            order_info = frequent_orders[name]
            cart_items.clear()
            for item, quantity in order_info['items'].items():
                cart_items[item] = {"price": product_prices[item], "quantity": quantity}
            gui.note_text.delete('1.0', tk.END)
            gui.note_text.insert('1.0', order_info['note'])
            update_total_price()
            top.destroy()

    load_button = tk.Button(top, text="Siparişi Yükle", command=load_selected_order)
    load_button.pack(pady=10)


 
"""Toplu Excel kaydı için kullanılan eski yardımcı kaldırıldı."""


def get_server_note():
    global server_note
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((default_server_ip, SERVER_PORT))
        client_socket.send("GET_SERVER_NOTE".encode())
        server_note = client_socket.recv(4096).decode()
        client_socket.close()
    except Exception as e:
        print(f"Sunucu notu alınırken hata oluştu: {e}")
        server_note = "Sunucu notu alınamadı."


def view_server_note():
    get_server_note()
    top = tk.Toplevel()
    top.title("Sunucu Notu")
    top.geometry("400x300")
    note_text = tk.Text(top, height=10, width=50)
    note_text.pack(pady=10)
    note_text.insert(tk.END, server_note)
    note_text.config(state=tk.DISABLED)
    close_button = tk.Button(top, text="Kapat", command=top.destroy)
    close_button.pack(pady=10)


def save_order_to_log(order_log_file, order_time, order, note, total_price):
    try:
        event = {
            "type": "ORDER_CREATED",
            "order_time": order_time,
            "order": order,
            "note": note,
            "total_price": total_price,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        append_client_order_event(order_log_file, event)
    except Exception as e:
        messagebox.showerror("Hata", f"Sipariş kaydedilirken bir hata oluştu: {e}")


def main():
    PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file = setup_storage()
    try:
        callbacks = {
            "history_show_last_4_orders": lambda: show_last_4_orders(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file),
            "settings_change_server_ip": change_server_ip,
            "settings_show_user_selection": lambda: show_user_selection(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file, first_time=False),
            "note_view_server_note": view_server_note,
            "frequent_show_frequent_orders": lambda: show_frequent_orders(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file),
            "frequent_add_frequent_order": lambda: add_frequent_order(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file),
            "update_total_price": update_total_price,
            "update_char_count": update_char_count,
            "update_cart": update_cart,
            "delete_from_cart": delete_from_cart,
            "clear_all_items": clear_all_items,
            "on_send": lambda: send(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file),
        }

        gui.create_gui(
            CLIENT_NAME,
            other_drinks,
            oralet_flavors,
            REFRESH_RATE,
            callbacks,
        )

        if not load_user_config(USER_CONFIG_FILE) or CLIENT_NAME is None:
            gui.root.withdraw()
            show_user_selection(PRICES_FILE, USER_CONFIG_FILE, order_log_file, frequent_orders_file, first_time=True)
            gui.root.deiconify()
        update_user_label()
        get_server_note()
        listen_thread = threading.Thread(target=listen_for_server_messages, args=(default_server_ip,), daemon=True)
        listen_thread.start()
        maintain_thread = threading.Thread(target=maintain_connection, args=(default_server_ip,), daemon=True)
        maintain_thread.start()
        gui.root.mainloop()
    except Exception as e:
        print(f"Program başlatılırken hata: {e}")
        messagebox.showerror("Kritik Hata", f"Program başlatılırken bir hata oluştu: {e}")


def maintain_connection(server_ip):
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.connect((server_ip, SERVER_PORT))
                while True:
                    try:
                        client_socket.send("PING".encode())
                        time.sleep(30)
                    except Exception as e:
                        print(f"Ping gönderilirken hata: {e}")
                        break
        except Exception as e:
            print(f"Bağlantı hatası: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()


