# Optimized Server Application - Full Featured
import socket
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import threading
import time
import json
import os
from collections import deque
import pygame

# Import optimized modules
from .config import server_config
from .data_manager import data_manager
from .admin_panels import admin_panel_manager

# Import original GUI modules (reuse existing GUI)
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server_app.gui import create_gui as gui_create_gui, display_order as gui_display_order

# Server state
orders = deque(maxlen=server_config.max_orders)
client_sockets = {}
active_orders = {}
active_order_count = 0
server_socket = None
root = None
order_frame = None

def main():
    """Optimized server main function"""
    print("🍵 Tea Order System Server v2.0 - Optimized")
    print("=" * 50)
    
    try:
        # Setup admin panel broadcast callback
        admin_panel_manager.broadcast_callback = broadcast_update
        
        # Create GUI
        global root, order_frame
        root, order_frame = gui_create_gui(
            show_last_4_orders,
            lambda: admin_panel_manager.manage_stock(),
            lambda: admin_panel_manager.show_main_admin_panel(),
            lambda: admin_panel_manager.manage_server_note(),
            on_close
        )
        
        # Start server
        start_server("0.0.0.0")
        
        print("Server started successfully!")
        print(f"Listening on port {server_config.server_port}")
        print(f"Data directory: {server_config.data_directory}")
        
        # Start GUI
        root.mainloop()
        
    except Exception as e:
        print(f"Server startup error: {e}")
        messagebox.showerror("Server Error", f"Failed to start server: {e}")

def start_server(server_ip):
    """Start the server with optimized connection handling"""
    global server_socket
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((server_ip, server_config.server_port))
        server_socket.listen(server_config.max_connections)
        
        accept_thread = threading.Thread(target=accept_connections, daemon=True)
        accept_thread.start()
        
    except Exception as e:
        print(f"Server start error: {e}")
        raise

def accept_connections():
    """Accept and handle client connections"""
    while True:
        try:
            client_socket, addr = server_socket.accept()
            client_socket.settimeout(server_config.connection_timeout)
            client_thread = threading.Thread(
                target=handle_client, 
                args=(client_socket, addr),
                daemon=True
            )
            client_thread.start()
        except Exception as e:
            print(f"Connection accept error: {e}")

def handle_client(client_socket, addr):
    """Handle individual client connections with optimizations"""
    client_name = None
    try:
        while True:
            data = client_socket.recv(4096).decode('utf-8')
            if not data:
                break
            
            # Process different message types
            if data.startswith("LISTEN:"):
                client_name = data.split(":", 1)[1]
                client_sockets[client_name] = client_socket
                print(f"Client {client_name} connected for listening from {addr}")
                
            elif data == "GET_COMPUTER_LIST":
                computers = data_manager.computers
                response = json.dumps(computers, ensure_ascii=False)
                client_socket.send(response.encode('utf-8'))
                
            elif data.startswith("CHECK_STOCK:"):
                items = data.split(":", 1)[1].split(",")
                response = check_stock_status(items)
                client_socket.send(response.encode('utf-8'))
                
            elif data == "GET_SERVER_NOTE":
                note = data_manager.server_note
                client_socket.send(note.encode('utf-8'))
                
            elif data == "PING":
                # Heartbeat response
                client_socket.send("PONG".encode('utf-8'))
                
            elif ":" in data and len(data.split(":")) >= 4:
                # Order message
                handle_order_message(data)
                
    except socket.timeout:
        print(f"Client {addr} timed out")
    except Exception as e:
        print(f"Client handling error from {addr}: {e}")
    finally:
        # Cleanup
        if client_name and client_name in client_sockets:
            del client_sockets[client_name]
        try:
            client_socket.close()
        except:
            pass

def handle_order_message(data):
    """Handle incoming order with optimizations"""
    try:
        parts = data.split(":", 3)
        if len(parts) >= 4:
            client_name, order, note, total_price = parts
            order_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Save order
            save_order(order_time, client_name, order, note)
            
            # Log order
            log_order_created(order_time, client_name, order, note, total_price)
            
            # Display order in GUI (thread-safe)
            if root and order_frame:
                root.after(0, lambda: display_order_in_gui(
                    order_time, client_name, order, note, total_price
                ))
            
            print(f"Order received from {client_name}: {order}")
            
    except Exception as e:
        print(f"Order handling error: {e}")

def display_order_in_gui(order_time, client_name, order, note, total_price):
    """Display order in GUI with error handling"""
    try:
        # Create a simple font settings object
        class FontSettings:
            CLIENT_NAME_SIZE = data_manager.font_settings.get("CLIENT_NAME_SIZE", 18)
            DATE_SIZE = data_manager.font_settings.get("DATE_SIZE", 10)
            ORDER_SIZE = data_manager.font_settings.get("ORDER_SIZE", 14)
            NOTE_SIZE = data_manager.font_settings.get("NOTE_SIZE", 12)
            PRICE_SIZE = data_manager.font_settings.get("PRICE_SIZE", 14)
        
        font_settings = FontSettings()
        
        gui_display_order(
            root,
            order_frame,
            font_settings,
            data_manager.computer_colors,
            order_time,
            client_name,
            order,
            note,
            total_price,
            update_order_status,
            send_status_to_client,
            remove_order,
            server_config.sound_file
        )
    except Exception as e:
        print(f"GUI display error: {e}")

def check_stock_status(items):
    """Check stock status for items"""
    out_of_stock = []
    for item in items:
        if not data_manager.stock.get(item, True):
            out_of_stock.append(item)
    
    if out_of_stock:
        return f"OUT_OF_STOCK:{','.join(out_of_stock)}"
    return "IN_STOCK"

def save_order(order_time, client_name, order, note):
    """Save order to active orders"""
    global active_orders, active_order_count
    active_orders[order_time] = {
        'client_name': client_name,
        'order': order,
        'note': note
    }
    active_order_count = len(active_orders)
    orders.append(f"{order_time} - {client_name}: {order}")

def log_order_created(order_time, client_name, order, note, total_price):
    """Log order creation"""
    event = {
        "type": "ORDER_CREATED",
        "order_time": order_time,
        "client_name": client_name,
        "order": order,
        "note": note,
        "total_price": total_price,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    data_manager.log_order(event)

def update_order_status(order_time, status, delivery_time):
    """Update order status"""
    event = {
        "type": "ORDER_UPDATED",
        "order_time": order_time,
        "status": status,
        "delivery_time": delivery_time,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    data_manager.log_order(event)

def send_status_to_client(client_name, status):
    """Send status update to client"""
    if client_name in client_sockets:
        try:
            client_sockets[client_name].send(status.encode('utf-8'))
        except Exception as e:
            print(f"Failed to send status to {client_name}: {e}")
            # Remove dead connection
            del client_sockets[client_name]

def remove_order(order_container):
    """Remove order from display"""
    global active_order_count, active_orders
    
    # Find order time from container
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
    """Reorganize order display"""
    if not order_frame:
        return
    
    orders_widgets = order_frame.winfo_children()
    for i, order in enumerate(orders_widgets):
        row = i // 4
        column = i % 4
        order.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")

def broadcast_update(update_type, data):
    """Broadcast updates to all connected clients"""
    if not client_sockets:
        return
    
    try:
        if update_type == 'prices':
            message = f"UPDATE_PRICES:{json.dumps(data, ensure_ascii=False)}"
        elif update_type == 'stock':
            message = f"UPDATE_STOCK:{json.dumps(data, ensure_ascii=False)}"
        elif update_type == 'menu':
            message = f"UPDATE_MENU:{json.dumps(data, ensure_ascii=False)}"
        elif update_type == 'note':
            message = f"UPDATE_NOTE:{data}"
        else:
            return
        
        # Send to all connected clients
        dead_clients = []
        for client_name, client_socket in client_sockets.items():
            try:
                # Add newline for message separation
                full_message = message + '\n'
                client_socket.send(full_message.encode('utf-8'))
                print(f"Sent to {client_name}: {message}")
            except Exception as e:
                print(f"Failed to broadcast to {client_name}: {e}")
                dead_clients.append(client_name)
        
        # Remove dead connections
        for client in dead_clients:
            del client_sockets[client]
        
        print(f"Broadcasted {update_type} update to {len(client_sockets)} clients")
        
    except Exception as e:
        print(f"Broadcast error: {e}")

def show_last_4_orders():
    """Show last 4 orders"""
    try:
        last_4_orders = list(orders)[-4:]
        orders_text = "\n\n".join(last_4_orders) if last_4_orders else "Henüz sipariş yok."
        
        top = tk.Toplevel(root)
        top.title("Son 4 Sipariş")
        top.geometry("600x400")
        
        text_widget = tk.Text(top, wrap=tk.WORD, font=("Arial", 12))
        scrollbar = tk.Scrollbar(top, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        text_widget.insert(tk.END, orders_text)
        text_widget.config(state=tk.DISABLED)
        
        tk.Button(top, text="Kapat", command=top.destroy,
                 font=("Arial", 11)).pack(pady=10)
        
    except Exception as e:
        messagebox.showerror("Hata", f"Sipariş geçmişi gösterilirken hata: {e}")

def on_close():
    """Cleanup on close"""
    global server_socket
    print("Shutting down server...")
    
    # Close all client connections
    for client_socket in client_sockets.values():
        try:
            client_socket.close()
        except:
            pass
    
    # Close server socket
    if server_socket:
        try:
            server_socket.close()
        except:
            pass
    
    # Quit GUI
    if root:
        root.quit()

if __name__ == "__main__":
    main()