# Modern GUI with Optimizations
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Dict, List, Optional, Callable, Any
import threading
import time
import sys
import os

# Add performance boost
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from performance_boost import performance_optimizer, FastGUIComponents

from .models import OrderModel, Observer, ProductCatalog, FrequentOrdersManager
from .error_handling import handle_errors
from .config import config

# Modern color scheme
COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'accent': '#F18F01',
    'success': '#28A745',
    'warning': '#FFC107',
    'danger': '#DC3545',
    'background': '#F8F9FA',
    'card': '#FFFFFF',
    'text': '#212529',
    'text_muted': '#6C757D',
    'border': '#DEE2E6'
}

class ModernWidget:
    def __init__(self):
        self.animations = {}
    
    def create_card(self, parent: tk.Widget, title: str = None, padding: int = 15) -> tk.Frame:
        # Main card frame
        card_frame = tk.Frame(
            parent,
            bg=COLORS['card'],
            relief='flat',
            bd=0,
            highlightbackground=COLORS['border'],
            highlightthickness=1
        )
        
        if title:
            self._add_card_header(card_frame, title, padding)
        
        return card_frame
    
    def _add_card_header(self, card_frame: tk.Frame, title: str, padding: int):
        header_frame = tk.Frame(card_frame, bg=COLORS['card'])
        header_frame.pack(fill='x', padx=padding, pady=(padding, 5))
        
        title_label = tk.Label(
            header_frame,
            text=title,
            font=(config.ui.font_family, 12, "bold"),
            bg=COLORS['card'],
            fg=COLORS['text']
        )
        title_label.pack(anchor='w')
        
        # Separator
        separator = tk.Frame(header_frame, height=2, bg=COLORS['border'])
        separator.pack(fill='x', pady=(5, 0))
    
    def create_button(self, parent: tk.Widget, text: str, command: Callable,
                     style: str = 'primary', width: int = None, height: int = None) -> tk.Button:
        
        color_schemes = {
            'primary': {'bg': COLORS['primary'], 'hover': '#1E5F7A'},
            'secondary': {'bg': COLORS['secondary'], 'hover': '#7A2B52'},
            'success': {'bg': COLORS['success'], 'hover': '#1E7E34'},
            'warning': {'bg': COLORS['warning'], 'hover': '#E0A800'},
            'danger': {'bg': COLORS['danger'], 'hover': '#C82333'},
            'light': {'bg': COLORS['card'], 'hover': COLORS['border']}
        }
        
        scheme = color_schemes.get(style, color_schemes['primary'])
        
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=(config.ui.font_family, config.ui.font_size, "bold"),
            bg=scheme['bg'],
            fg='white' if style != 'light' else COLORS['text'],
            activebackground=scheme['hover'],
            activeforeground='white',
            relief='flat',
            bd=0,
            cursor='hand2',
            padx=15,
            pady=8
        )
        
        if width:
            btn.config(width=width)
        if height:
            btn.config(height=height)
        
        # Add hover effects
        self._add_hover_effect(btn, scheme['bg'], scheme['hover'])
        
        return btn
    
    def _add_hover_effect(self, widget: tk.Widget, normal_color: str, hover_color: str):
        def on_enter(e):
            widget.config(bg=hover_color)
        
        def on_leave(e):
            widget.config(bg=normal_color)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def create_option_menu(self, parent: tk.Widget, variable: tk.StringVar, *options) -> tk.OptionMenu:
        # Ensure we have at least one option
        if not options:
            options = ("Yükleniyor...",)
        menu = tk.OptionMenu(parent, variable, *options)
        menu.config(
            font=(config.ui.font_family, config.ui.font_size),
            bg=COLORS['card'],
            fg=COLORS['text'],
            activebackground=COLORS['primary'],
            activeforeground='white',
            relief='flat',
            bd=1,
            highlightthickness=0
        )
        menu["menu"].config(
            font=(config.ui.font_family, config.ui.font_size),
            bg=COLORS['card'],
            fg=COLORS['text'],
            activebackground=COLORS['primary'],
            activeforeground='white'
        )
        return menu

class VirtualizedListbox:
    def __init__(self, parent: tk.Widget, height: int = 10):
        self.parent = parent
        self.height = height
        self.data: List[str] = []
        self.visible_start = 0
        self.visible_end = height
        self.selection_callback: Optional[Callable] = None
        
        self._create_widgets()
        self._update_display()
    
    def _create_widgets(self):
        self.frame = tk.Frame(self.parent)
        
        self.listbox = tk.Listbox(
            self.frame,
            height=self.height,
            font=(config.ui.font_family, config.ui.font_size),
            selectmode=tk.SINGLE,
            bg=COLORS['card'],
            fg=COLORS['text'],
            selectbackground=COLORS['primary'],
            selectforeground='white',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightcolor=COLORS['primary'],
            highlightbackground=COLORS['border']
        )
        
        self.scrollbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL)
        self.scrollbar.config(command=self._on_scroll)
        self.listbox.config(yscrollcommand=self.scrollbar.set)
        
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.listbox.bind('<MouseWheel>', self._on_mousewheel)
        self.listbox.bind('<<ListboxSelect>>', self._on_selection)
    
    def set_data(self, data: List[str]):
        self.data = data
        self._update_display()
        self._update_scrollbar()
    
    def append_data(self, item: str):
        self.data.append(item)
        self._update_display()
        self._update_scrollbar()
    
    def clear_data(self):
        self.data.clear()
        self._update_display()
        self._update_scrollbar()
    
    def get_selection(self) -> Optional[str]:
        selection = self.listbox.curselection()
        if selection:
            virtual_index = self.visible_start + selection[0]
            if 0 <= virtual_index < len(self.data):
                return self.data[virtual_index]
        return None
    
    def set_selection_callback(self, callback: Callable):
        self.selection_callback = callback
    
    def _update_display(self):
        self.listbox.delete(0, tk.END)
        
        visible_data = self.data[self.visible_start:self.visible_end]
        for item in visible_data:
            self.listbox.insert(tk.END, item)
    
    def _update_scrollbar(self):
        if len(self.data) <= self.height:
            self.scrollbar.set(0, 1)
        else:
            top = self.visible_start / len(self.data)
            bottom = self.visible_end / len(self.data)
            self.scrollbar.set(top, bottom)
    
    def _on_scroll(self, *args):
        if args[0] == 'moveto':
            fraction = float(args[1])
            self.visible_start = int(fraction * len(self.data))
        elif args[0] == 'scroll':
            delta = int(args[1])
            self.visible_start += delta
        
        self.visible_start = max(0, min(self.visible_start, len(self.data) - self.height))
        self.visible_end = min(self.visible_start + self.height, len(self.data))
        
        self._update_display()
        self._update_scrollbar()
    
    def _on_mousewheel(self, event):
        delta = -1 if event.delta > 0 else 1
        self._on_scroll('scroll', delta, 'units')
    
    def _on_selection(self, event):
        if self.selection_callback:
            selected_item = self.get_selection()
            if selected_item:
                self.selection_callback(selected_item)
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        self.frame.grid(**kwargs)

class OrderView(Observer):
    def __init__(self, parent: tk.Widget, order_model: OrderModel):
        self.parent = parent
        self.order_model = order_model
        self.modern_widget = ModernWidget()
        
        # GUI components
        self.cart_listbox: Optional[VirtualizedListbox] = None
        self.total_label: Optional[tk.Label] = None
        self.note_text: Optional[tk.Text] = None
        self.char_count_label: Optional[tk.Label] = None
        
        # Create widgets first
        self.create_widgets()
        
        # Attach to model AFTER widgets are created
        self.order_model.attach(self)
        
        # Force initial update
        self.refresh_cart_display()
        self.update_total_display(self.order_model.get_total_price())
    
    def create_widgets(self):
        # Cart section
        cart_card = self.modern_widget.create_card(self.parent, "🛒 Sepetim")
        cart_card.pack(fill='both', expand=True, padx=10, pady=5)
        
        cart_content = tk.Frame(cart_card, bg=COLORS['card'])
        cart_content.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Virtualized listbox for cart items
        self.cart_listbox = VirtualizedListbox(cart_content, height=8)
        self.cart_listbox.pack(fill='both', expand=True, pady=10)
        
        # Action buttons
        self._create_action_buttons(cart_content)
        
        # Note section
        self._create_note_section()
        
        # Total and order section
        self._create_order_section()
    
    def _create_action_buttons(self, parent: tk.Widget):
        button_frame = tk.Frame(parent, bg=COLORS['card'])
        button_frame.pack(fill='x', pady=10)
        
        self.remove_btn = self.modern_widget.create_button(
            button_frame, "🗑️ Seçili Sil", self._remove_selected, 'danger', width=12
        )
        self.remove_btn.pack(side='left', padx=(0, 5))
        
        self.clear_btn = self.modern_widget.create_button(
            button_frame, "🗑️ Temizle", self._clear_cart, 'danger', width=12
        )
        self.clear_btn.pack(side='right')
    
    def _create_note_section(self):
        note_card = self.modern_widget.create_card(self.parent, "📝 Sipariş Notu")
        note_card.pack(fill='x', padx=10, pady=5)
        
        note_content = tk.Frame(note_card, bg=COLORS['card'])
        note_content.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        self.note_text = tk.Text(
            note_content,
            height=3,
            font=(config.ui.font_family, config.ui.font_size),
            bg=COLORS['card'],
            fg=COLORS['text'],
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightcolor=COLORS['primary'],
            highlightbackground=COLORS['border'],
            wrap='word'
        )
        self.note_text.pack(fill='both', expand=True, pady=5)
        self.note_text.bind('<KeyRelease>', self._on_note_changed)
        
        self.char_count_label = tk.Label(
            note_content,
            text="Karakter: 0/120",
            font=(config.ui.font_family, 8),
            bg=COLORS['card'],
            fg=COLORS['text_muted']
        )
        self.char_count_label.pack(anchor='e')
    
    def _create_order_section(self):
        order_card = self.modern_widget.create_card(self.parent, "💰 Sipariş Özeti")
        order_card.pack(fill='x', padx=10, pady=5)
        
        order_content = tk.Frame(order_card, bg=COLORS['card'])
        order_content.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Total price
        total_frame = tk.Frame(order_content, bg=COLORS['card'])
        total_frame.pack(fill='x', pady=10)
        
        tk.Label(
            total_frame,
            text="Toplam:",
            font=(config.ui.font_family, 12, "bold"),
            bg=COLORS['card'],
            fg=COLORS['text']
        ).pack(side='left')
        
        self.total_label = tk.Label(
            total_frame,
            text="0.00 ₺",
            font=(config.ui.font_family, 14, "bold"),
            bg=COLORS['card'],
            fg=COLORS['success']
        )
        self.total_label.pack(side='right')
        
        # Store original background color for reset
        self.total_label_original_bg = COLORS['card']
    
    def update(self, event_type: str, data: Any) -> None:
        """Observer pattern - react to model changes"""
        if event_type in ["item_added", "item_removed", "items_cleared"]:
            self.refresh_cart_display()
        elif event_type == "total_changed":
            self.update_total_display(data)
        elif event_type == "note_changed":
            self.update_note_display(data)
    
    def refresh_cart_display(self):
        if not self.cart_listbox:
            return
        
        # Direct update without throttling for cart display
        items = self.order_model.get_items()
        display_items = [
            f"{item.quantity} x {item.name}"
            for item in items
        ]
        self.cart_listbox.set_data(display_items)
    
    def update_total_display(self, total: float):
        if self.total_label:
            # Direct update without throttling for total price
            self.total_label.config(text=f"{total:.2f} ₺")
            # Flash animation only if total > 0
            if total > 0:
                self._flash_total_label()
            else:
                self.total_label.config(bg=self.total_label_original_bg)
    
    def update_note_display(self, note: str):
        if self.note_text and self.note_text.get('1.0', 'end-1c') != note:
            self.note_text.delete('1.0', tk.END)
            self.note_text.insert('1.0', note)
    
    def _flash_total_label(self):
        if not self.total_label:
            return
        
        # Flash with success color, then return to original
        self.total_label.config(bg=COLORS['success'])
        self.parent.after(200, lambda: self.total_label.config(bg=self.total_label_original_bg))
    
    def _remove_selected(self):
        selected_item = self.cart_listbox.get_selection()
        if selected_item and ' x ' in selected_item:
            item_name = selected_item.split(' x ', 1)[1]
            self.order_model.remove_item(item_name)
    
    def _clear_cart(self):
        if not self.order_model.is_empty():
            result = messagebox.askyesno("Onay", "Sepeti temizlemek istediğinizden emin misiniz?")
            if result:
                self.order_model.clear_items()
                self.order_model.set_note("")  # Note'u da temizle
    
    def _on_note_changed(self, event=None):
        if self.note_text:
            note = self.note_text.get('1.0', 'end-1c')
            
            # Update character count
            char_count = len(note)
            self.char_count_label.config(text=f"Karakter: {char_count}/120")
            
            # Change color if over limit
            if char_count > 120:
                self.note_text.config(bg="#FFE6E6")  # Light red
                self.char_count_label.config(fg=COLORS['danger'])
            else:
                self.note_text.config(bg=COLORS['card'])
                self.char_count_label.config(fg=COLORS['text_muted'])
            
            # Update model
            try:
                self.order_model.set_note(note)
            except Exception as e:
                # Error is already handled by the model
                pass

class ProductSelectionView:
    def __init__(self, parent: tk.Widget, order_model: OrderModel, product_catalog: ProductCatalog):
        self.parent = parent
        self.order_model = order_model
        self.product_catalog = product_catalog
        self.modern_widget = ModernWidget()
        
        # Variables for product options
        self.large_tea_var = tk.BooleanVar()
        self.open_tea_var = tk.BooleanVar()
        self.coffee_type_var = tk.StringVar(value="sade")
        self.duble_coffee_var = tk.BooleanVar()
        self.duble_less_grounds_var = tk.BooleanVar()
        self.oralet_type_var = tk.StringVar()
        
        # GUI references for dynamic updates
        self.oralet_option_menu: Optional[tk.OptionMenu] = None
        self.other_drinks_frame: Optional[tk.Frame] = None
        
        # Button references for stock status updates
        self.tea_button: Optional[tk.Button] = None
        self.coffee_button: Optional[tk.Button] = None
        self.oralet_button: Optional[tk.Button] = None
        self.other_drink_buttons: Dict[str, tk.Button] = {}
        
        self.create_widgets()
        self.update_stock_status()
    
    def create_widgets(self):
        # Products in a 2x2 grid layout
        products_grid = tk.Frame(self.parent, bg=COLORS['background'])
        products_grid.pack(fill='both', expand=True)
        
        # Configure grid weights
        products_grid.grid_rowconfigure(0, weight=1)
        products_grid.grid_rowconfigure(1, weight=1)
        products_grid.grid_columnconfigure(0, weight=1)
        products_grid.grid_columnconfigure(1, weight=1)
        
        # Create product sections
        self._create_tea_section(products_grid)
        self._create_coffee_section(products_grid)
        self._create_oralet_section(products_grid)
        self._create_other_drinks_section(products_grid)
    
    def _create_tea_section(self, parent: tk.Widget):
        tea_card = self.modern_widget.create_card(parent, "🍵 Çay")
        tea_card.grid(row=0, column=0, padx=(0, 8), pady=(0, 8), sticky='nsew')
        
        tea_content = tk.Frame(tea_card, bg=COLORS['card'])
        tea_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Tea controls
        tea_controls = tk.Frame(tea_content, bg=COLORS['card'])
        tea_controls.pack(pady=8)
        
        tk.Checkbutton(
            tea_controls,
            text="Büyük Boy",
            variable=self.large_tea_var,
            command=self.update_stock_status,  # Update stock when changed
            font=(config.ui.font_family, config.ui.font_size),
            bg=COLORS['card'],
            fg=COLORS['text'],
            selectcolor=COLORS['card'],
            activebackground=COLORS['card']
        ).pack()
        
        tk.Checkbutton(
            tea_controls,
            text="Açık",
            variable=self.open_tea_var,
            command=self.update_stock_status,  # Update stock when changed
            font=(config.ui.font_family, config.ui.font_size),
            bg=COLORS['card'],
            fg=COLORS['text'],
            selectcolor=COLORS['card'],
            activebackground=COLORS['card']
        ).pack()
        
        self.tea_button = self.modern_widget.create_button(
            tea_content,
            "🍵 Çay Ekle",
            self._add_tea,
            'primary',
            width=15
        )
        self.tea_button.pack()
    
    def _create_coffee_section(self, parent: tk.Widget):
        coffee_card = self.modern_widget.create_card(parent, "☕ Türk Kahvesi")
        coffee_card.grid(row=0, column=1, padx=(8, 0), pady=(0, 8), sticky='nsew')
        
        coffee_content = tk.Frame(coffee_card, bg=COLORS['card'])
        coffee_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Coffee type selection
        coffee_option_menu = self.modern_widget.create_option_menu(
            coffee_content, self.coffee_type_var, "sade", "orta", "şekerli"
        )
        coffee_option_menu.pack(pady=5)
        
        # Add trace to update stock status when coffee type changes
        self.coffee_type_var.trace('w', lambda *args: self.update_stock_status())
        
        # Coffee checkboxes
        coffee_checks = tk.Frame(coffee_content, bg=COLORS['card'])
        coffee_checks.pack(pady=5)
        
        tk.Checkbutton(
            coffee_checks,
            text="Duble",
            variable=self.duble_coffee_var,
            font=(config.ui.font_family, 8),
            bg=COLORS['card'],
            fg=COLORS['text'],
            selectcolor=COLORS['card'],
            activebackground=COLORS['card'],
            command=lambda: [self._update_coffee_checkboxes(), self.update_stock_status()]
        ).pack(side='left', padx=2)
        
        tk.Checkbutton(
            coffee_checks,
            text="Az Telveli",
            variable=self.duble_less_grounds_var,
            font=(config.ui.font_family, 8),
            bg=COLORS['card'],
            fg=COLORS['text'],
            selectcolor=COLORS['card'],
            activebackground=COLORS['card'],
            command=lambda: [self._update_coffee_checkboxes(), self.update_stock_status()]
        ).pack(side='left', padx=2)
        
        self.coffee_button = self.modern_widget.create_button(
            coffee_content,
            "☕ Kahve Ekle",
            self._add_coffee,
            'secondary',
            width=15
        )
        self.coffee_button.pack(pady=5)
    
    def _create_oralet_section(self, parent: tk.Widget):
        oralet_card = self.modern_widget.create_card(parent, "🧃 Oralet")
        oralet_card.grid(row=1, column=0, padx=(0, 8), pady=(8, 0), sticky='nsew')
        
        self.oralet_content = tk.Frame(oralet_card, bg=COLORS['card'])
        self.oralet_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Initialize oralet flavors
        flavors = self.product_catalog.get_oralet_flavors()
        if not flavors:
            flavors = ["portakal"]  # Default flavor if none available
        
        if flavors:
            self.oralet_type_var.set(flavors[0])
        
        self.oralet_option_menu = self.modern_widget.create_option_menu(
            self.oralet_content, self.oralet_type_var, *flavors
        )
        self.oralet_option_menu.pack(pady=8)
        
        # Add trace to update stock status when oralet flavor changes
        self.oralet_type_var.trace('w', lambda *args: self.update_stock_status())
        
        self.oralet_button = self.modern_widget.create_button(
            self.oralet_content,
            "🧃 Oralet Ekle",
            self._add_oralet,
            'warning',
            width=15
        )
        self.oralet_button.pack()
    
    def _create_other_drinks_section(self, parent: tk.Widget):
        other_card = self.modern_widget.create_card(parent, "🥤 Diğer İçecekler")
        other_card.grid(row=1, column=1, padx=(8, 0), pady=(8, 0), sticky='nsew')
        
        other_content = tk.Frame(other_card, bg=COLORS['card'])
        other_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Create scrollable frame for other drinks
        canvas = tk.Canvas(other_content, bg=COLORS['card'], highlightthickness=0)
        scrollbar = tk.Scrollbar(other_content, orient="vertical", command=canvas.yview)
        self.other_drinks_frame = tk.Frame(canvas, bg=COLORS['card'])
        
        self.other_drinks_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.other_drinks_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Add other drinks buttons
        self._update_other_drinks_buttons()
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", _on_mousewheel)
    
    def _update_other_drinks_buttons(self):
        if not self.other_drinks_frame:
            return
        
        # Clear existing buttons
        for child in self.other_drinks_frame.winfo_children():
            child.destroy()
        self.other_drink_buttons.clear()
        
        # Add new buttons
        for drink in self.product_catalog.get_other_drinks():
            btn = self.modern_widget.create_button(
                self.other_drinks_frame,
                drink,
                lambda d=drink: self._add_other_drink(d),
                'light',
                width=18
            )
            btn.pack(pady=2, fill='x')
            self.other_drink_buttons[drink] = btn
    
    def update_menu(self, menu_data: Dict[str, Any]):
        """Update menu items from server data"""
        print(f"Updating menu with data: {menu_data}")
        
        # Update oralet flavors
        if 'oralet_flavors' in menu_data:
            new_flavors = menu_data['oralet_flavors']
            print(f"Updating oralet flavors: {new_flavors}")
            
            if new_flavors and self.oralet_option_menu:
                # Get current selection
                current_selection = self.oralet_type_var.get()
                
                # Destroy old menu
                self.oralet_option_menu.destroy()
                
                # Set new value if current is not in new list
                if current_selection not in new_flavors:
                    self.oralet_type_var.set(new_flavors[0])
                
                # Create new menu
                self.oralet_option_menu = self.modern_widget.create_option_menu(
                    self.oralet_content, self.oralet_type_var, *new_flavors
                )
                self.oralet_option_menu.pack(pady=8)
                
                # Re-add trace
                self.oralet_type_var.trace('w', lambda *args: self.update_stock_status())
                
                print("Oralet menu updated successfully")
        
        # Update other drinks
        if 'other_drinks' in menu_data:
            print(f"Updating other drinks: {menu_data['other_drinks']}")
            self._update_other_drinks_buttons()
            print("Other drinks updated successfully")
        
        # Update stock status after menu changes
        self.update_stock_status()
    
    def update_stock_status(self):
        """Update button colors based on stock status with performance optimization"""
        # Batch all updates for better performance
        updates = []
        
        # Prepare tea button update
        if self.tea_button:
            is_large = self.large_tea_var.get()
            is_open = self.open_tea_var.get()
            
            if is_open and is_large:
                tea_name = "Açık Büyük Çay"
            elif is_open:
                tea_name = "Açık Çay"
            elif is_large:
                tea_name = "Büyük Çay"
            else:
                tea_name = "Çay"
                
            if not self.product_catalog.is_in_stock(tea_name):
                updates.append((self.tea_button.config, (), {'bg': COLORS['danger'], 'fg': 'white', 'text': "🍵 Çay (Stokta Yok)"}))
            else:
                updates.append((self.tea_button.config, (), {'bg': COLORS['primary'], 'fg': 'white', 'text': "🍵 Çay Ekle"}))
        
        # Prepare coffee button update
        if self.coffee_button:
            coffee_name = self._create_coffee_name()
            if not self.product_catalog.is_in_stock(coffee_name):
                updates.append((self.coffee_button.config, (), {'bg': COLORS['danger'], 'fg': 'white', 'text': "☕ Kahve (Stokta Yok)"}))
            else:
                updates.append((self.coffee_button.config, (), {'bg': COLORS['secondary'], 'fg': 'white', 'text': "☕ Kahve Ekle"}))
        
        # Prepare oralet button update
        if self.oralet_button:
            flavor = self.oralet_type_var.get()
            if flavor:
                oralet_name = f"Oralet ({flavor})"
                if not self.product_catalog.is_in_stock(oralet_name):
                    updates.append((self.oralet_button.config, (), {'bg': COLORS['danger'], 'fg': 'white', 'text': "🧃 Oralet (Stokta Yok)"}))
                else:
                    updates.append((self.oralet_button.config, (), {'bg': COLORS['warning'], 'fg': 'white', 'text': "🧃 Oralet Ekle"}))
        
        # Prepare other drink button updates
        for drink_name, button in self.other_drink_buttons.items():
            if not self.product_catalog.is_in_stock(drink_name):
                updates.append((button.config, (), {'bg': COLORS['danger'], 'fg': 'white', 'text': f"{drink_name} (Stokta Yok)"}))
            else:
                updates.append((button.config, (), {'bg': '#E9ECEF', 'fg': COLORS['text'], 'text': drink_name}))
        
        # Apply all updates in batch
        def apply_updates():
            for update_func, args, kwargs in updates:
                try:
                    update_func(**kwargs)
                except Exception as e:
                    print(f"Stock update error: {e}")
        
        performance_optimizer.throttled_update(apply_updates)
    
    @handle_errors("Adding tea to order")
    def _add_tea(self):
        # Determine tea name based on checkboxes
        is_large = self.large_tea_var.get()
        is_open = self.open_tea_var.get()
        
        if is_open and is_large:
            tea_name = "Açık Büyük Çay"
        elif is_open:
            tea_name = "Açık Çay"
        elif is_large:
            tea_name = "Büyük Çay"
        else:
            tea_name = "Çay"
        
        # Check stock first
        if not self.product_catalog.is_in_stock(tea_name):
            messagebox.showwarning("Stok Uyarısı", f"{tea_name} şu anda stokta yok!")
            return
        
        price = self.product_catalog.get_price(tea_name)
        if price is not None:
            self.order_model.add_item(tea_name, price)
        else:
            messagebox.showwarning("Fiyat Hatası", f"{tea_name} için fiyat bulunamadı!")
    
    @handle_errors("Adding coffee to order")
    def _add_coffee(self):
        coffee_name = self._create_coffee_name()
        
        # Check stock first
        if not self.product_catalog.is_in_stock(coffee_name):
            messagebox.showwarning("Stok Uyarısı", f"{coffee_name} şu anda stokta yok!")
            return
        
        price = self.product_catalog.get_price(coffee_name)
        if price is not None:
            self.order_model.add_item(coffee_name, price)
        else:
            messagebox.showwarning("Fiyat Hatası", f"{coffee_name} için fiyat bulunamadı!")
    
    @handle_errors("Adding oralet to order")
    def _add_oralet(self):
        flavor = self.oralet_type_var.get()
        if flavor:
            oralet_name = f"Oralet ({flavor})"
            
            # Check stock first
            if not self.product_catalog.is_in_stock(oralet_name):
                messagebox.showwarning("Stok Uyarısı", f"{oralet_name} şu anda stokta yok!")
                return
            
            price = self.product_catalog.get_price(oralet_name)
            if price is not None:
                self.order_model.add_item(oralet_name, price)
            else:
                messagebox.showwarning("Fiyat Hatası", f"{oralet_name} için fiyat bulunamadı!")
    
    @handle_errors("Adding other drink to order")
    def _add_other_drink(self, drink_name: str):
        # Check stock first
        if not self.product_catalog.is_in_stock(drink_name):
            messagebox.showwarning("Stok Uyarısı", f"{drink_name} şu anda stokta yok!")
            return
        
        price = self.product_catalog.get_price(drink_name)
        if price is not None:
            self.order_model.add_item(drink_name, price)
        else:
            messagebox.showwarning("Fiyat Hatası", f"{drink_name} için fiyat bulunamadı!")
    
    def _create_coffee_name(self) -> str:
        coffee_type = self.coffee_type_var.get()
        if self.duble_less_grounds_var.get():
            return f"Duble Az Telveli Kahve ({coffee_type})"
        elif self.duble_coffee_var.get():
            return f"Duble Kahve ({coffee_type})"
        return f"Kahve ({coffee_type})"
    
    def _update_coffee_checkboxes(self):
        if self.duble_less_grounds_var.get():
            self.duble_coffee_var.set(False)
        elif self.duble_coffee_var.get():
            self.duble_less_grounds_var.set(False)
    
    def update_menu(self, menu_data: Dict[str, List[str]]):
        """Update menu items from server"""
        print(f"Updating menu with data: {menu_data}")
        self.product_catalog.update_menu(menu_data)
        
        # Update oralet flavors
        if 'oralet_flavors' in menu_data:
            flavors = menu_data['oralet_flavors']
            print(f"Updating oralet flavors: {flavors}")
            if flavors and self.oralet_option_menu:
                try:
                    # Store current parent
                    parent = self.oralet_option_menu.master
                    
                    # Destroy old menu
                    self.oralet_option_menu.destroy()
                    
                    # Set new value
                    current_value = self.oralet_type_var.get()
                    if current_value not in flavors:
                        self.oralet_type_var.set(flavors[0])
                    
                    # Create new menu
                    self.oralet_option_menu = self.modern_widget.create_option_menu(
                        parent, self.oralet_type_var, *flavors
                    )
                    self.oralet_option_menu.pack(pady=8)
                    
                    # Add trace to update stock status when oralet flavor changes
                    self.oralet_type_var.trace('w', lambda *args: self.update_stock_status())
                    
                    print("Oralet menu updated successfully")
                except Exception as e:
                    print(f"Error updating oralet menu: {e}")
        
        # Update other drinks
        if 'other_drinks' in menu_data:
            print(f"Updating other drinks: {menu_data['other_drinks']}")
            try:
                self._update_other_drinks_buttons()
                print("Other drinks updated successfully")
            except Exception as e:
                print(f"Error updating other drinks: {e}")

def create_main_window(order_model: OrderModel, product_catalog: ProductCatalog) -> tk.Tk:
    """Create the main application window"""
    root = tk.Tk()
    root.title("Çay Ocağı Sipariş Sistemi - v2.0 (Optimized)")
    root.geometry(f"{config.ui.window_width}x{config.ui.window_height}")
    root.configure(bg=COLORS['background'])
    
    # Center window
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - config.ui.window_width) // 2
    y = (screen_height - config.ui.window_height) // 2
    root.geometry(f"{config.ui.window_width}x{config.ui.window_height}+{x}+{y}")
    
    # Create header
    header_frame = tk.Frame(root, bg=COLORS['primary'], height=60)
    header_frame.pack(fill='x')
    header_frame.pack_propagate(False)
    
    title_label = tk.Label(
        header_frame,
        text="☕ Çay Ocağı Sipariş Sistemi (Optimized)",
        font=(config.ui.font_family, 18, "bold"),
        bg=COLORS['primary'],
        fg='white'
    )
    title_label.pack(side='left', padx=20, pady=15)
    
    # Main content area
    main_frame = tk.Frame(root, bg=COLORS['background'])
    main_frame.pack(fill='both', expand=True, padx=15, pady=15)
    
    # Left panel - Product selection
    left_panel = tk.Frame(main_frame, bg=COLORS['background'])
    left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
    
    # Right panel - Cart and order
    right_panel = tk.Frame(main_frame, bg=COLORS['background'], width=400)
    right_panel.pack(side='right', fill='y', padx=(10, 0))
    right_panel.pack_propagate(False)
    
    # Create views
    product_view = ProductSelectionView(left_panel, order_model, product_catalog)
    order_view = OrderView(right_panel, order_model)
    
    # Attach order view as observer to order model
    order_model.attach(order_view)
    print("OrderView attached to OrderModel as observer")
    
    # Store references for external access
    root.product_view = product_view
    root.order_view = order_view
    
    return root 
   
    # Left panel - Product selection
    left_panel = tk.Frame(main_frame, bg=COLORS['background'])
    left_panel.pack(side='left', fill='both', expand=True)
    
    # Right panel - Cart and order
    right_panel = tk.Frame(main_frame, bg=COLORS['background'], width=400)
    right_panel.pack(side='right', fill='y', padx=(10, 0))
    right_panel.pack_propagate(False)
    
    # Create views
    product_view = ProductSelectionView(left_panel, order_model, product_catalog)
    order_view = OrderView(right_panel, order_model)
    
    # Store references for external access
    root.product_view = product_view
    root.order_view = order_view
    
    return root