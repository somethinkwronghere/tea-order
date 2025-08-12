import tkinter as tk
from tkinter import messagebox, simpledialog
import pygame
import os
from datetime import datetime


def create_gui(show_last_4_orders_cb, manage_stock_cb, admin_panel_cb, manage_note_cb, on_close_cb):
    root = tk.Tk()
    root.title("Gelen Siparişler")
    root.attributes('-fullscreen', True)

    menubar = tk.Menu(root)
    root.config(menu=menubar)
    root.tk_setPalette(background='SystemButtonFace')
    root.option_add('*tearOff', False)

    def on_close():
        if on_close_cb:
            on_close_cb()

    root.protocol("WM_DELETE_WINDOW", on_close)

    history_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Geçmiş", menu=history_menu)
    history_menu.add_command(label="Son 4 Siparişi Göster", command=show_last_4_orders_cb)

    stock_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Stok", menu=stock_menu)
    stock_menu.add_command(label="Stok Yönetimi", command=manage_stock_cb)

    admin_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Admin", menu=admin_menu)
    admin_menu.add_command(label="Admin Paneli", command=admin_panel_cb)

    settings_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Ayarlar", menu=settings_menu)
    settings_menu.add_command(label="IP Değiştir", command=lambda: None)
    settings_menu.add_command(label="Tam Ekrandan Çık", command=lambda: root.attributes('-fullscreen', False))
    settings_menu.add_command(label="Tam Ekran Yap", command=lambda: root.attributes('-fullscreen', True))

    note_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Not", menu=note_menu)
    note_menu.add_command(label="Not Yönetimi", command=manage_note_cb)

    container = tk.Frame(root)
    container.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(container)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    order_frame = tk.Frame(canvas)
    order_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=order_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    root.bind('<F11>', lambda event: root.attributes('-fullscreen', True))
    root.bind('<Escape>', lambda event: on_close())

    for i in range(4):
        order_frame.grid_columnconfigure(i, weight=1)

    return root, order_frame


def display_order(root,
                  order_frame,
                  fonts_module,
                  computer_colors,
                  order_time,
                  client_name,
                  order,
                  note,
                  total_price,
                  update_order_in_excel_cb,
                  send_status_to_client_cb,
                  remove_order_cb,
                  sound_file):
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        if os.path.exists(sound_file):
            sound = pygame.mixer.Sound(sound_file)
            sound.play()
    except Exception as e:
        print(f"Ses çalma hatası: {e}")

    order_color = computer_colors.get(client_name, "#FFFFFF")
    current_orders = len(order_frame.winfo_children())
    row = current_orders // 4
    column = current_orders % 4

    order_container = tk.Frame(order_frame, bg=order_color, bd=2, relief=tk.RAISED)
    order_container.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")

    computer_label = tk.Label(order_container, text=client_name, bg=order_color, font=("Arial", fonts_module.CLIENT_NAME_SIZE, "bold"))
    computer_label.pack(side=tk.TOP, padx=5, pady=5)

    def blink():
        current_color = computer_label.cget("foreground")
        next_color = "red" if current_color == "black" else "black"
        computer_label.config(foreground=next_color)
        computer_label.after(500, blink)

    blink()

    date_label = tk.Label(order_container, text=order_time, bg=order_color, font=("Arial", fonts_module.DATE_SIZE))
    date_label.pack(side=tk.TOP, padx=5, pady=2)

    order_label = tk.Label(order_container, text=order, bg=order_color, wraplength=380, justify=tk.LEFT, font=("Arial", fonts_module.ORDER_SIZE))
    order_label.pack(side=tk.TOP, padx=10, pady=10, fill=tk.BOTH, expand=True)

    if note:
        note_label = tk.Label(order_container, text=f"Not: {note}", bg=order_color, wraplength=380, justify=tk.LEFT, font=("Arial", fonts_module.NOTE_SIZE))
        note_label.pack(side=tk.TOP, padx=10, pady=5)

    price_label = tk.Label(order_container, text=f"Toplam: {total_price}", bg=order_color, font=("Arial", fonts_module.PRICE_SIZE, "bold"))
    price_label.pack(side=tk.TOP, padx=10, pady=5)

    timer_label = tk.Label(order_container, text="", bg=order_color, font=("Arial", 12))
    timer_label.pack(side=tk.BOTTOM, padx=5, pady=5)

    last_click_time = {"delivered": 0, "canceled": 0}

    def update_order_status(status):
        import time
        current_time = time.time()
        if current_time - last_click_time[status] < 1:
            if status == "delivered":
                delivery_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                update_order_in_excel_cb(order_time, "Teslim Edildi", delivery_time)
                send_status_to_client_cb(client_name, "DELIVERED")
                remove_order_cb(order_container)
            elif status == "canceled":
                reason = _show_cancel_reason_dialog(root)
                if reason:
                    update_order_in_excel_cb(order_time, "İptal Edildi", "")
                    send_status_to_client_cb(client_name, f"CANCELED:{reason}")
                    remove_order_cb(order_container)
        else:
            last_click_time[status] = current_time

    def update_timer():
        now = datetime.now()
        elapsed_time = now - datetime.strptime(order_time, "%Y-%m-%d %H:%M:%S")
        minutes, seconds = divmod(elapsed_time.seconds, 60)
        timer_label.config(text=f"Süre: {minutes:02d}:{seconds:02d}")
        timer_label.after(1000, update_timer)

    update_timer()

    button_frame = tk.Frame(order_container, bg=order_color)
    button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
    tk.Button(button_frame, text="Teslim Edildi", bg="green", fg="white",
              command=lambda: update_order_status("delivered"), font=("Arial", 12), width=12, height=1).pack(side=tk.LEFT, padx=5, pady=5, expand=True, fill=tk.X)
    tk.Button(button_frame, text="İptal Edildi", bg="red", fg="white",
              command=lambda: update_order_status("canceled"), font=("Arial", 12), width=12, height=1).pack(side=tk.RIGHT, padx=5, pady=5, expand=True, fill=tk.X)


def _show_cancel_reason_dialog(root):
    cancel_dialog = tk.Toplevel(root)
    cancel_dialog.title("İptal Nedeni")
    cancel_dialog.geometry("300x200")
    tk.Label(cancel_dialog, text="İptal nedenini seçin:", font=("Arial", 12)).pack(pady=10)
    reason_var = tk.StringVar()
    reasons = ["1. Stokta Yok", "2. Çalışma Saati Dışı", "3. Diğer"]
    for reason in reasons:
        tk.Radiobutton(cancel_dialog, text=reason, variable=reason_var, value=reason, font=("Arial", 10)).pack(anchor='w', padx=20)
    def on_confirm():
        selected_reason = reason_var.get()
        if selected_reason == "3. Diğer":
            other_reason = tk.simpledialog.askstring("Diğer Neden", "Lütfen iptal nedenini girin:", parent=cancel_dialog)
            if other_reason:
                cancel_dialog.destroy()
                reason_var.set(f"3. Diğer: {other_reason}")
        elif selected_reason:
            cancel_dialog.destroy()
        else:
            messagebox.showwarning("Uyarı", "Lütfen bir neden seçin.", parent=cancel_dialog)
    tk.Button(cancel_dialog, text="Onayla", command=on_confirm, font=("Arial", 12)).pack(pady=20)
    cancel_dialog.transient(root)
    cancel_dialog.grab_set()
    root.wait_window(cancel_dialog)
    return reason_var.get()


