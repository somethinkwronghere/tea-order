# Admin Panel Management
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from typing import Callable, Optional

from .data_manager import data_manager

class AdminPanelManager:
    """Manages all admin panels and operations"""
    
    def __init__(self, broadcast_callback: Optional[Callable] = None):
        self.broadcast_callback = broadcast_callback
    
    def show_main_admin_panel(self):
        """Show main admin panel"""
        top = tk.Toplevel()
        top.title("Admin Paneli")
        top.geometry("600x400")
        
        # Center window
        top.transient()
        top.grab_set()
        
        # Title
        title_label = tk.Label(top, text="🔧 Admin Paneli", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=20)
        
        # Button frame
        button_frame = tk.Frame(top)
        button_frame.pack(expand=True)
        
        # Admin buttons in grid
        buttons = [
            ("👥 Bilgisayar/Kişi Yönetimi", self.manage_computers),
            ("💰 Fiyat Yönetimi", self.manage_prices),
            ("📦 Stok Yönetimi", self.manage_stock),
            ("🍽️ Menü Yönetimi", self.manage_menu),
            ("🎨 Yazı Boyutları", self.manage_fonts),
            ("📝 Sunucu Notu", self.manage_server_note),
        ]
        
        for i, (text, command) in enumerate(buttons):
            row = i // 2
            col = i % 2
            
            btn = tk.Button(button_frame, text=text, command=command,
                           font=("Arial", 12), width=25, height=2,
                           bg="#4CAF50", fg="white", relief="raised")
            btn.grid(row=row, column=col, padx=10, pady=10)
        
        # Close button
        close_btn = tk.Button(top, text="Kapat", command=top.destroy,
                             font=("Arial", 12), bg="#f44336", fg="white")
        close_btn.pack(pady=20)
    
    def manage_computers(self):
        """Computer/User management panel - Optimized version"""
        top = tk.Toplevel()
        top.title("Bilgisayar/Kişi Yönetimi")
        top.geometry("700x600")
        
        # Make window modal but not blocking
        top.transient()
        top.focus_set()
        
        # Title
        title_frame = tk.Frame(top)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(title_frame, text="👥 Bilgisayar/Kişi Yönetimi", 
                font=("Arial", 16, "bold")).pack()
        
        # Search frame
        search_frame = tk.Frame(top)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(search_frame, text="🔍 Arama:", font=("Arial", 10)).pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Arial", 10))
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Info frame
        info_frame = tk.Frame(top)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        count_label = tk.Label(info_frame, text="", font=("Arial", 10), fg="gray")
        count_label.pack(anchor="w")
        
        # Main content frame
        content_frame = tk.Frame(top)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for better performance
        columns = ("index", "name", "color")
        tree = tk.ttk.Treeview(content_frame, columns=columns, show="headings", height=15)
        
        # Column headers
        tree.heading("index", text="#")
        tree.heading("name", text="Bilgisayar/Kişi Adı")
        tree.heading("color", text="Renk")
        
        # Column widths
        tree.column("index", width=50)
        tree.column("name", width=400)
        tree.column("color", width=100)
        
        # Scrollbar for treeview
        tree_scroll = tk.Scrollbar(content_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        def populate_tree():
            """Populate tree with computer data"""
            # Clear existing items
            for item in tree.get_children():
                tree.delete(item)
            
            search_text = search_var.get().lower()
            filtered_computers = []
            
            for i, computer in enumerate(data_manager.computers):
                if not search_text or search_text in computer.lower():
                    filtered_computers.append((i + 1, computer))
            
            # Add items to tree
            for index, computer in filtered_computers:
                color = data_manager.computer_colors.get(computer, "#FFFFFF")
                tree.insert("", tk.END, values=(index, computer, color))
            
            # Update count
            count_label.config(text=f"Toplam: {len(data_manager.computers)} | Görünen: {len(filtered_computers)}")
        
        def on_search_change(*args):
            """Handle search changes"""
            populate_tree()
        
        search_var.trace("w", on_search_change)
        
        def refresh_list():
            populate_tree()
        
        def add_computer():
            name = simpledialog.askstring("Yeni Bilgisayar/Kişi", "İsim girin:")
            if name:
                if data_manager.add_computer(name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{name}' eklendi.")
                else:
                    messagebox.showerror("Hata", "Bu isim zaten mevcut!")
        
        def edit_computer():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir öğe seçin!")
                return
            
            item = selection[0]
            values = tree.item(item, "values")
            old_name = values[1]
            
            new_name = simpledialog.askstring("Düzenle", "Yeni isim:", 
                                             initialvalue=old_name)
            if new_name and new_name != old_name:
                if data_manager.update_computer_name(old_name, new_name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{old_name}' -> '{new_name}' güncellendi.")
                else:
                    messagebox.showerror("Hata", "Bu isim zaten mevcut!")
        
        def delete_computer():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir öğe seçin!")
                return
            
            item = selection[0]
            values = tree.item(item, "values")
            name = values[1]
            
            if messagebox.askyesno("Onay", f"'{name}' silinsin mi?"):
                if data_manager.remove_computer(name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{name}' silindi.")
        
        def move_up():
            selection = tree.selection()
            if not selection:
                return
            
            item = selection[0]
            values = tree.item(item, "values")
            index = int(values[0]) - 1  # Convert to 0-based index
            
            if index == 0:
                return
            
            data_manager.computers[index-1], data_manager.computers[index] = \
                data_manager.computers[index], data_manager.computers[index-1]
            data_manager.save_computers()
            refresh_list()
            
            # Reselect the moved item
            for child in tree.get_children():
                child_values = tree.item(child, "values")
                if child_values[1] == values[1]:
                    tree.selection_set(child)
                    break
        
        def move_down():
            selection = tree.selection()
            if not selection:
                return
            
            item = selection[0]
            values = tree.item(item, "values")
            index = int(values[0]) - 1  # Convert to 0-based index
            
            if index >= len(data_manager.computers) - 1:
                return
            
            data_manager.computers[index+1], data_manager.computers[index] = \
                data_manager.computers[index], data_manager.computers[index+1]
            data_manager.save_computers()
            refresh_list()
            
            # Reselect the moved item
            for child in tree.get_children():
                child_values = tree.item(child, "values")
                if child_values[1] == values[1]:
                    tree.selection_set(child)
                    break
        
        # Double click to edit
        tree.bind("<Double-1>", lambda e: edit_computer())
        
        # Buttons
        btn_frame = tk.Frame(top)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(btn_frame, text="➕ Ekle", command=add_computer,
                 font=("Arial", 10), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="✏️ Düzenle", command=edit_computer,
                 font=("Arial", 10), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="🗑️ Sil", command=delete_computer,
                 font=("Arial", 10), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="⬆️ Yukarı", command=move_up,
                 font=("Arial", 10), bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="⬇️ Aşağı", command=move_down,
                 font=("Arial", 10), bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="🔄 Yenile", command=refresh_list,
                 font=("Arial", 10), bg="#9C27B0", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="❌ Kapat", command=top.destroy,
                 font=("Arial", 10), bg="#607D8B", fg="white").pack(side=tk.RIGHT, padx=2)
        
        # Initialize list
        populate_tree()
        search_entry.focus_set()
        
        def refresh_list():
            listbox.delete(0, tk.END)
            for computer in data_manager.computers:
                listbox.insert(tk.END, computer)
        
        def add_computer():
            name = simpledialog.askstring("Yeni Bilgisayar/Kişi", "İsim girin:")
            if name:
                if data_manager.add_computer(name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{name}' eklendi.")
                else:
                    messagebox.showerror("Hata", "Bu isim zaten mevcut!")
        
        def edit_computer():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir öğe seçin!")
                return
            
            old_name = listbox.get(selection[0])
            new_name = simpledialog.askstring("Düzenle", "Yeni isim:", 
                                             initialvalue=old_name)
            if new_name and new_name != old_name:
                if data_manager.update_computer_name(old_name, new_name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{old_name}' -> '{new_name}' güncellendi.")
                else:
                    messagebox.showerror("Hata", "Bu isim zaten mevcut!")
        
        def delete_computer():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir öğe seçin!")
                return
            
            name = listbox.get(selection[0])
            if messagebox.askyesno("Onay", f"'{name}' silinsin mi?"):
                if data_manager.remove_computer(name):
                    refresh_list()
                    messagebox.showinfo("Başarılı", f"'{name}' silindi.")
        
        def move_up():
            selection = listbox.curselection()
            if not selection or selection[0] == 0:
                return
            
            idx = selection[0]
            data_manager.computers[idx-1], data_manager.computers[idx] = \
                data_manager.computers[idx], data_manager.computers[idx-1]
            data_manager.save_computers()
            refresh_list()
            listbox.selection_set(idx-1)
        
        def move_down():
            selection = listbox.curselection()
            if not selection or selection[0] >= len(data_manager.computers) - 1:
                return
            
            idx = selection[0]
            data_manager.computers[idx+1], data_manager.computers[idx] = \
                data_manager.computers[idx], data_manager.computers[idx+1]
            data_manager.save_computers()
            refresh_list()
            listbox.selection_set(idx+1)
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Ekle", command=add_computer,
                 font=("Arial", 10), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="✏️ Düzenle", command=edit_computer,
                 font=("Arial", 10), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🗑️ Sil", command=delete_computer,
                 font=("Arial", 10), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="⬆️ Yukarı", command=move_up,
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=15)
        tk.Button(btn_frame, text="⬇️ Aşağı", command=move_down,
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Initialize list
        refresh_list()
    
    def manage_prices(self):
        """Price management panel - Optimized version"""
        top = tk.Toplevel()
        top.title("Fiyat Yönetimi")
        top.geometry("900x700")
        
        # Make window modal but not blocking
        top.transient()
        top.focus_set()
        
        # Title
        title_frame = tk.Frame(top)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(title_frame, text="💰 Fiyat Yönetimi", 
                font=("Arial", 16, "bold")).pack()
        
        # Search frame
        search_frame = tk.Frame(top)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(search_frame, text="🔍 Arama:", font=("Arial", 10)).pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Arial", 10))
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Main content frame
        content_frame = tk.Frame(top)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for better performance
        columns = ("product", "current_price", "new_price")
        tree = tk.ttk.Treeview(content_frame, columns=columns, show="headings", height=20)
        
        # Column headers
        tree.heading("product", text="Ürün")
        tree.heading("current_price", text="Mevcut Fiyat (₺)")
        tree.heading("new_price", text="Yeni Fiyat")
        
        # Column widths
        tree.column("product", width=300)
        tree.column("current_price", width=150)
        tree.column("new_price", width=150)
        
        # Scrollbar for treeview
        tree_scroll = tk.Scrollbar(content_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Store entries for updates
        entries = {}
        
        def populate_tree(filter_text=""):
            """Populate tree with price data"""
            # Clear existing items
            for item in tree.get_children():
                tree.delete(item)
            
            entries.clear()
            
            # Add items
            for product, price in sorted(data_manager.prices.items()):
                if filter_text.lower() in product.lower():
                    item_id = tree.insert("", tk.END, values=(product, f"{price:.2f}", f"{price:.2f}"))
                    entries[item_id] = {"product": product, "current_price": price}
        
        def on_search(*args):
            """Filter items based on search"""
            populate_tree(search_var.get())
        
        search_var.trace("w", on_search)
        
        # Edit functionality
        def on_item_double_click(event):
            """Handle double click to edit price"""
            item = tree.selection()[0] if tree.selection() else None
            if not item:
                return
            
            product = entries[item]["product"]
            current_price = entries[item]["current_price"]
            
            new_price = tk.simpledialog.askfloat(
                "Fiyat Düzenle",
                f"{product}\nYeni fiyat girin:",
                initialvalue=current_price,
                minvalue=0.0
            )
            
            if new_price is not None:
                if data_manager.update_price(product, new_price):
                    # Update tree display
                    tree.item(item, values=(product, f"{new_price:.2f}", f"{new_price:.2f}"))
                    entries[item]["current_price"] = new_price
                    
                    messagebox.showinfo("Başarılı", f"{product} fiyatı {new_price:.2f} ₺ olarak güncellendi")
                    
                    # Broadcast update
                    if self.broadcast_callback:
                        self.broadcast_callback('prices', data_manager.prices)
                else:
                    messagebox.showerror("Hata", "Fiyat güncellenemedi!")
        
        tree.bind("<Double-1>", on_item_double_click)
        
        # Bottom buttons
        button_frame = tk.Frame(top)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def bulk_update():
            """Bulk price update dialog"""
            bulk_window = tk.Toplevel(top)
            bulk_window.title("Toplu Fiyat Güncelleme")
            bulk_window.geometry("400x200")
            bulk_window.transient(top)
            bulk_window.grab_set()
            
            tk.Label(bulk_window, text="Toplu Fiyat Güncelleme", 
                    font=("Arial", 12, "bold")).pack(pady=10)
            
            # Percentage increase
            percent_frame = tk.Frame(bulk_window)
            percent_frame.pack(pady=10)
            tk.Label(percent_frame, text="Yüzde artış:").pack(side=tk.LEFT)
            percent_var = tk.StringVar(value="0")
            percent_entry = tk.Entry(percent_frame, textvariable=percent_var, width=10)
            percent_entry.pack(side=tk.LEFT, padx=5)
            tk.Label(percent_frame, text="%").pack(side=tk.LEFT)
            
            def apply_bulk_update():
                try:
                    percent = float(percent_var.get())
                    updated_count = 0
                    
                    for product, current_price in data_manager.prices.items():
                        new_price = current_price * (1 + percent / 100)
                        if data_manager.update_price(product, new_price):
                            updated_count += 1
                    
                    if updated_count > 0:
                        messagebox.showinfo("Başarılı", f"{updated_count} fiyat güncellendi!")
                        if self.broadcast_callback:
                            self.broadcast_callback('prices', data_manager.prices)
                        populate_tree(search_var.get())  # Refresh display
                        bulk_window.destroy()
                    
                except ValueError:
                    messagebox.showerror("Hata", "Geçerli bir yüzde değeri girin!")
            
            btn_frame = tk.Frame(bulk_window)
            btn_frame.pack(pady=20)
            tk.Button(btn_frame, text="Uygula", command=apply_bulk_update,
                     bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame, text="İptal", command=bulk_window.destroy,
                     bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)
        
        # Buttons
        tk.Button(button_frame, text="📝 Çift tıklayarak düzenleyin", 
                 font=("Arial", 10), state=tk.DISABLED).pack(side=tk.LEFT)
        tk.Button(button_frame, text="📊 Toplu Güncelleme", command=bulk_update,
                 font=("Arial", 10), bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="🔄 Yenile", 
                 command=lambda: populate_tree(search_var.get()),
                 font=("Arial", 10), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Kapat", command=top.destroy,
                 font=("Arial", 10), bg="#f44336", fg="white").pack(side=tk.RIGHT, padx=5)
        
        # Initial population
        populate_tree()
        
        # Focus on search entry
        search_entry.focus_set()
    
    def manage_stock(self):
        """Stock management panel - Optimized version"""
        top = tk.Toplevel()
        top.title("Stok Yönetimi")
        top.geometry("900x700")
        
        # Make window modal but not blocking
        top.transient()
        top.focus_set()
        
        # Title
        title_frame = tk.Frame(top)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(title_frame, text="📦 Stok Yönetimi", 
                font=("Arial", 16, "bold")).pack()
        
        # Search frame
        search_frame = tk.Frame(top)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(search_frame, text="🔍 Arama:", font=("Arial", 10)).pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=("Arial", 10))
        search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Filter frame
        filter_frame = tk.Frame(top)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        filter_var = tk.StringVar(value="all")
        tk.Label(filter_frame, text="📋 Filtre:", font=("Arial", 10)).pack(side=tk.LEFT)
        tk.Radiobutton(filter_frame, text="Tümü", variable=filter_var, value="all",
                      font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(filter_frame, text="Stokta Var", variable=filter_var, value="in_stock",
                      font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(filter_frame, text="Stok Yok", variable=filter_var, value="out_of_stock",
                      font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        # Main content frame
        content_frame = tk.Frame(top)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for better performance
        columns = ("product", "status", "actions")
        tree = tk.ttk.Treeview(content_frame, columns=columns, show="headings", height=20)
        
        # Column headers
        tree.heading("product", text="Ürün")
        tree.heading("status", text="Stok Durumu")
        tree.heading("actions", text="İşlemler")
        
        # Column widths
        tree.column("product", width=400)
        tree.column("status", width=150)
        tree.column("actions", width=200)
        
        # Scrollbar for treeview
        tree_scroll = tk.Scrollbar(content_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Store item data
        item_data = {}
        
        def populate_tree():
            """Populate tree with stock data"""
            # Clear existing items
            for item in tree.get_children():
                tree.delete(item)
            
            item_data.clear()
            
            search_text = search_var.get().lower()
            filter_value = filter_var.get()
            
            # Add items
            for product, is_active in sorted(data_manager.stock.items()):
                # Apply search filter
                if search_text and search_text not in product.lower():
                    continue
                
                # Apply status filter
                if filter_value == "in_stock" and not is_active:
                    continue
                elif filter_value == "out_of_stock" and is_active:
                    continue
                
                status_text = "✅ Stokta Var" if is_active else "❌ Stok Yok"
                actions_text = "Çift tıklayarak değiştir"
                
                item_id = tree.insert("", tk.END, values=(product, status_text, actions_text))
                item_data[item_id] = {"product": product, "status": is_active}
                
                # Color coding
                if is_active:
                    tree.set(item_id, "status", "✅ Stokta Var")
                else:
                    tree.set(item_id, "status", "❌ Stok Yok")
        
        def on_search_change(*args):
            """Handle search/filter changes"""
            populate_tree()
        
        search_var.trace("w", on_search_change)
        filter_var.trace("w", on_search_change)
        
        # Double click to toggle stock
        def on_item_double_click(event):
            """Handle double click to toggle stock status"""
            item = tree.selection()[0] if tree.selection() else None
            if not item:
                return
            
            product = item_data[item]["product"]
            current_status = item_data[item]["status"]
            new_status = not current_status
            
            if data_manager.update_stock(product, new_status):
                # Update tree display
                status_text = "✅ Stokta Var" if new_status else "❌ Stok Yok"
                tree.item(item, values=(product, status_text, "Çift tıklayarak değiştir"))
                item_data[item]["status"] = new_status
                
                # Broadcast update
                if self.broadcast_callback:
                    self.broadcast_callback('stock', data_manager.stock)
                
                # Show confirmation
                status_msg = "stokta" if new_status else "stok dışı"
                messagebox.showinfo("Başarılı", f"{product} {status_msg} olarak işaretlendi!")
            else:
                messagebox.showerror("Hata", "Stok durumu güncellenemedi!")
        
        tree.bind("<Double-1>", on_item_double_click)
        
        # Bottom buttons
        button_frame = tk.Frame(top)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def toggle_all_stock(status):
            """Toggle all visible items to same status"""
            if messagebox.askyesno("Onay", 
                                  f"Tüm görünen ürünleri {'stokta' if status else 'stok dışı'} olarak işaretlemek istediğinizden emin misiniz?"):
                updated_count = 0
                for item_id, data in item_data.items():
                    product = data["product"]
                    if data_manager.update_stock(product, status):
                        updated_count += 1
                
                if updated_count > 0:
                    messagebox.showinfo("Başarılı", f"{updated_count} ürün güncellendi!")
                    if self.broadcast_callback:
                        self.broadcast_callback('stock', data_manager.stock)
                    populate_tree()  # Refresh display
        
        # Buttons
        tk.Button(button_frame, text="📝 Çift tıklayarak değiştirin", 
                 font=("Arial", 10), state=tk.DISABLED).pack(side=tk.LEFT)
        tk.Button(button_frame, text="✅ Tümünü Stokta", 
                 command=lambda: toggle_all_stock(True),
                 font=("Arial", 10), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Tümünü Stok Dışı", 
                 command=lambda: toggle_all_stock(False),
                 font=("Arial", 10), bg="#FF5722", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="🔄 Yenile", command=populate_tree,
                 font=("Arial", 10), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Kapat", command=top.destroy,
                 font=("Arial", 10), bg="#f44336", fg="white").pack(side=tk.RIGHT, padx=5)
        
        # Initial population
        populate_tree()
        
        # Focus on search entry
        search_entry.focus_set()
    
    def manage_menu(self):
        """Menu management panel - Optimized version"""
        top = tk.Toplevel()
        top.title("Menü Yönetimi")
        top.geometry("800x600")
        
        # Make window modal but not blocking
        top.transient()
        top.focus_set()
        
        # Title
        title_frame = tk.Frame(top)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(title_frame, text="🍽️ Menü Yönetimi", 
                font=("Arial", 16, "bold")).pack()
        
        # Notebook for tabs
        notebook = tk.ttk.Notebook(top)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Tab 1: Other Drinks
        drinks_frame = tk.Frame(notebook)
        notebook.add(drinks_frame, text="🥤 Diğer İçecekler")
        
        # Drinks management
        drinks_top_frame = tk.Frame(drinks_frame)
        drinks_top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(drinks_top_frame, text="Mevcut İçecekler:", 
                font=("Arial", 12, "bold")).pack(anchor="w")
        
        # Drinks listbox with scrollbar
        drinks_list_frame = tk.Frame(drinks_frame)
        drinks_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        drinks_scrollbar = tk.Scrollbar(drinks_list_frame)
        drinks_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        drinks_listbox = tk.Listbox(drinks_list_frame, font=("Arial", 11),
                                   yscrollcommand=drinks_scrollbar.set)
        drinks_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        drinks_scrollbar.config(command=drinks_listbox.yview)
        
        # Drinks buttons
        drinks_btn_frame = tk.Frame(drinks_frame)
        drinks_btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Tab 2: Oralet Flavors
        flavors_frame = tk.Frame(notebook)
        notebook.add(flavors_frame, text="🧃 Oralet Aromaları")
        
        # Flavors management
        flavors_top_frame = tk.Frame(flavors_frame)
        flavors_top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(flavors_top_frame, text="Mevcut Aromalar:", 
                font=("Arial", 12, "bold")).pack(anchor="w")
        
        # Flavors listbox with scrollbar
        flavors_list_frame = tk.Frame(flavors_frame)
        flavors_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        flavors_scrollbar = tk.Scrollbar(flavors_list_frame)
        flavors_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        flavors_listbox = tk.Listbox(flavors_list_frame, font=("Arial", 11),
                                    yscrollcommand=flavors_scrollbar.set)
        flavors_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        flavors_scrollbar.config(command=flavors_listbox.yview)
        
        # Flavors buttons
        flavors_btn_frame = tk.Frame(flavors_frame)
        flavors_btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def refresh_lists():
            # Refresh drinks list
            drinks_listbox.delete(0, tk.END)
            for drink in data_manager.other_drinks:
                drinks_listbox.insert(tk.END, drink)
            
            # Refresh flavors list
            flavors_listbox.delete(0, tk.END)
            for flavor in data_manager.oralet_flavors:
                flavors_listbox.insert(tk.END, flavor)
        
        # Drinks management
        def add_drink():
            name = simpledialog.askstring("Yeni İçecek", "İçecek adı:")
            if name:
                if data_manager.add_menu_item(name):
                    refresh_lists()
                    messagebox.showinfo("Başarılı", f"'{name}' eklendi.")
                    # Broadcast menu update
                    if self.broadcast_callback:
                        self.broadcast_callback('menu', data_manager.get_menu_data())
                        self.broadcast_callback('prices', data_manager.prices)
                        self.broadcast_callback('stock', data_manager.stock)
                else:
                    messagebox.showerror("Hata", "Bu içecek zaten mevcut!")
        
        def edit_drink():
            selection = drinks_listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir içecek seçin!")
                return
            
            old_name = drinks_listbox.get(selection[0])
            new_name = simpledialog.askstring("İçecek Düzenle", "Yeni ad:", 
                                             initialvalue=old_name)
            if new_name and new_name != old_name:
                idx = data_manager.other_drinks.index(old_name)
                data_manager.other_drinks[idx] = new_name
                
                # Update prices and stock
                if old_name in data_manager.prices:
                    data_manager.prices[new_name] = data_manager.prices.pop(old_name)
                if old_name in data_manager.stock:
                    data_manager.stock[new_name] = data_manager.stock.pop(old_name)
                
                data_manager.save_menu()
                data_manager.save_prices()
                data_manager.save_stock()
                refresh_lists()
                messagebox.showinfo("Başarılı", f"'{old_name}' -> '{new_name}' güncellendi.")
                
                # Broadcast updates
                if self.broadcast_callback:
                    self.broadcast_callback('menu', data_manager.get_menu_data())
                    self.broadcast_callback('prices', data_manager.prices)
                    self.broadcast_callback('stock', data_manager.stock)
        
        def delete_drink():
            selection = drinks_listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir içecek seçin!")
                return
            
            name = drinks_listbox.get(selection[0])
            if messagebox.askyesno("Onay", f"'{name}' silinsin mi?"):
                if data_manager.remove_menu_item(name):
                    refresh_lists()
                    messagebox.showinfo("Başarılı", f"'{name}' silindi.")
                    # Broadcast menu update
                    if self.broadcast_callback:
                        self.broadcast_callback('menu', data_manager.get_menu_data())
        
        # Flavors management
        def add_flavor():
            name = simpledialog.askstring("Yeni Aroma", "Aroma adı:")
            if name:
                if data_manager.add_oralet_flavor(name):
                    refresh_lists()
                    messagebox.showinfo("Başarılı", f"'{name}' aroması eklendi.")
                    # Broadcast updates
                    if self.broadcast_callback:
                        self.broadcast_callback('menu', data_manager.get_menu_data())
                        self.broadcast_callback('prices', data_manager.prices)
                        self.broadcast_callback('stock', data_manager.stock)
                else:
                    messagebox.showerror("Hata", "Bu aroma zaten mevcut!")
        
        def edit_flavor():
            selection = flavors_listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir aroma seçin!")
                return
            
            old_name = flavors_listbox.get(selection[0])
            new_name = simpledialog.askstring("Aroma Düzenle", "Yeni ad:", 
                                             initialvalue=old_name)
            if new_name and new_name != old_name:
                idx = data_manager.oralet_flavors.index(old_name)
                data_manager.oralet_flavors[idx] = new_name
                
                # Update prices and stock
                old_key = f"Oralet ({old_name})"
                new_key = f"Oralet ({new_name})"
                if old_key in data_manager.prices:
                    data_manager.prices[new_key] = data_manager.prices.pop(old_key)
                if old_key in data_manager.stock:
                    data_manager.stock[new_key] = data_manager.stock.pop(old_key)
                
                data_manager.save_flavors()
                data_manager.save_prices()
                data_manager.save_stock()
                refresh_lists()
                messagebox.showinfo("Başarılı", f"'{old_name}' -> '{new_name}' güncellendi.")
                
                # Broadcast updates
                if self.broadcast_callback:
                    self.broadcast_callback('menu', data_manager.get_menu_data())
                    self.broadcast_callback('prices', data_manager.prices)
                    self.broadcast_callback('stock', data_manager.stock)
        
        def delete_flavor():
            selection = flavors_listbox.curselection()
            if not selection:
                messagebox.showwarning("Uyarı", "Lütfen bir aroma seçin!")
                return
            
            name = flavors_listbox.get(selection[0])
            if messagebox.askyesno("Onay", f"'{name}' aroması silinsin mi?"):
                if data_manager.remove_oralet_flavor(name):
                    refresh_lists()
                    messagebox.showinfo("Başarılı", f"'{name}' aroması silindi.")
                    # Broadcast updates
                    if self.broadcast_callback:
                        self.broadcast_callback('menu', data_manager.get_menu_data())
                        self.broadcast_callback('prices', data_manager.prices)
                        self.broadcast_callback('stock', data_manager.stock)
        
        # Drinks buttons
        tk.Button(drinks_btn_frame, text="➕ Ekle", command=add_drink,
                 font=("Arial", 9), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(drinks_btn_frame, text="✏️ Düzenle", command=edit_drink,
                 font=("Arial", 9), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(drinks_btn_frame, text="🗑️ Sil", command=delete_drink,
                 font=("Arial", 9), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=2)
        
        # Flavors buttons
        tk.Button(flavors_btn_frame, text="➕ Ekle", command=add_flavor,
                 font=("Arial", 9), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(flavors_btn_frame, text="✏️ Düzenle", command=edit_flavor,
                 font=("Arial", 9), bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=2)
        tk.Button(flavors_btn_frame, text="🗑️ Sil", command=delete_flavor,
                 font=("Arial", 9), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=2)
        
        # Initialize lists
        refresh_lists()
    
    def manage_fonts(self):
        """Font settings management panel"""
        top = tk.Toplevel()
        top.title("Yazı Boyutu Ayarları")
        top.geometry("400x450")
        
        # Main frame
        main_frame = tk.Frame(top)
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="🎨 Yazı Boyutu Ayarları", 
                font=("Arial", 14, "bold")).pack(pady=(0, 20))
        
        # Settings frame
        settings_frame = tk.Frame(main_frame)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        entries = {}
        settings = [
            ("Müşteri İsmi Boyutu:", "CLIENT_NAME_SIZE"),
            ("Tarih Boyutu:", "DATE_SIZE"),
            ("Sipariş Boyutu:", "ORDER_SIZE"),
            ("Not Boyutu:", "NOTE_SIZE"),
            ("Fiyat Boyutu:", "PRICE_SIZE"),
        ]
        
        for i, (label_text, key) in enumerate(settings):
            tk.Label(settings_frame, text=label_text, 
                    font=("Arial", 11)).grid(row=i, column=0, pady=10, padx=5, sticky="e")
            
            entry = tk.Entry(settings_frame, width=5, font=("Arial", 11))
            entry.insert(0, str(data_manager.font_settings.get(key, 12)))
            entry.grid(row=i, column=1, pady=10, padx=5)
            entries[key] = entry
            
            # Example text
            example_texts = {
                "CLIENT_NAME_SIZE": "Müşteri-101",
                "DATE_SIZE": "2024-03-18",
                "ORDER_SIZE": "1x Çay",
                "NOTE_SIZE": "Not: Şekersiz",
                "PRICE_SIZE": "50.00 TL"
            }
            
            current_size = data_manager.font_settings.get(key, 12)
            tk.Label(settings_frame, text=f"Örnek: {example_texts[key]}", 
                    font=("Arial", current_size)).grid(row=i, column=2, pady=10, 
                                                      padx=(20, 5), sticky="w")
        
        def save_settings():
            try:
                for key, entry in entries.items():
                    value = int(entry.get())
                    if value < 1 or value > 72:
                        raise ValueError("Yazı boyutu 1 ile 72 arasında olmalıdır!")
                    data_manager.font_settings[key] = value
                
                data_manager.save_font_settings()
                messagebox.showinfo("Başarılı", "Yazı boyutları kaydedildi!")
                top.destroy()
            except ValueError as e:
                messagebox.showerror("Hata", str(e))
        
        # Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Kaydet", command=save_settings,
                 font=("Arial", 11), bg="#4CAF50", fg="white", width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="İptal", command=top.destroy,
                 font=("Arial", 11), bg="#f44336", fg="white", width=10).pack(side=tk.LEFT, padx=5)
    
    def manage_server_note(self):
        """Server note management panel"""
        top = tk.Toplevel()
        top.title("Sunucu Notu Yönetimi")
        top.geometry("500x400")
        
        # Main frame
        main_frame = tk.Frame(top)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="📝 Sunucu Notu", 
                font=("Arial", 14, "bold")).pack(pady=(0, 20))
        
        # Text area
        text_frame = tk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(text_frame, yscrollcommand=scrollbar.set,
                             font=("Arial", 11), wrap=tk.WORD)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Load current note
        text_widget.insert(tk.END, data_manager.server_note)
        
        def save_note():
            note = text_widget.get('1.0', 'end-1c')
            data_manager.save_server_note(note)
            messagebox.showinfo("Başarılı", "Sunucu notu kaydedildi!")
            
            # Broadcast note update
            if self.broadcast_callback:
                self.broadcast_callback('note', note)
        
        def clear_note():
            if messagebox.askyesno("Onay", "Notu temizlemek istediğinizden emin misiniz?"):
                text_widget.delete('1.0', tk.END)
        
        # Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Kaydet", command=save_note,
                 font=("Arial", 11), bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="🗑️ Temizle", command=clear_note,
                 font=("Arial", 11), bg="#FF9800", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Kapat", command=top.destroy,
                 font=("Arial", 11), bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)

# Global admin panel manager
admin_panel_manager = AdminPanelManager()