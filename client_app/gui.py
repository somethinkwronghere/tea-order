import tkinter as tk
from tkinter import messagebox, Listbox, ttk

# Module-level references to important widgets/state
root = None
cart = None
note_text = None
total_price_var = None
char_count_label = None
user_label = None

# Widgets used by menu update logic from main
oralet_frame = None
oralet_option_menu = None
oralet_type_var = None
other_frame = None
other_scrollable_frame = None

# Modern color scheme
COLORS = {
    'primary': '#2E86AB',      # Blue
    'secondary': '#A23B72',    # Purple
    'accent': '#F18F01',       # Orange
    'success': '#C73E1D',      # Red-orange
    'background': '#F5F5F5',   # Light gray
    'card': '#FFFFFF',         # White
    'text': '#2C3E50',         # Dark blue-gray
    'text_light': '#7F8C8D',   # Light gray
    'border': '#E0E0E0'        # Light border
}

def create_option_menu(parent, variable, *options):
    """Create a styled option menu"""
    menu = tk.OptionMenu(parent, variable, *options)
    menu.config(
        font=("Segoe UI", 10),
        bg=COLORS['card'],
        fg=COLORS['text'],
        activebackground=COLORS['primary'],
        activeforeground='white',
        relief='flat',
        bd=1,
        highlightthickness=0
    )
    menu["menu"].config(
        font=("Segoe UI", 10),
        bg=COLORS['card'],
        fg=COLORS['text'],
        activebackground=COLORS['primary'],
        activeforeground='white'
    )
    return menu

def create_styled_button(parent, text, command, style='primary', width=None, height=None):
    """Create a styled button with consistent appearance"""
    colors = {
        'primary': {'bg': COLORS['primary'], 'fg': 'white', 'active_bg': '#1E5F7A'},
        'secondary': {'bg': COLORS['secondary'], 'fg': 'white', 'active_bg': '#7A2B52'},
        'accent': {'bg': COLORS['accent'], 'fg': 'white', 'active_bg': '#C17301'},
        'success': {'bg': COLORS['success'], 'fg': 'white', 'active_bg': '#A02E17'},
        'danger': {'bg': '#E74C3C', 'fg': 'white', 'active_bg': '#C0392B'},
        'light': {'bg': COLORS['card'], 'fg': COLORS['text'], 'active_bg': COLORS['border']}
    }
    
    color_scheme = colors.get(style, colors['primary'])
    
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        bg=color_scheme['bg'],
        fg=color_scheme['fg'],
        activebackground=color_scheme['active_bg'],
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
    
    # Hover effects
    def on_enter(e):
        btn.config(bg=color_scheme['active_bg'])
    
    def on_leave(e):
        btn.config(bg=color_scheme['bg'])
    
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    
    return btn

def create_card_frame(parent, title=None, padding=15):
    """Create a card-style frame with shadow effect"""
    # Outer frame for shadow effect
    shadow_frame = tk.Frame(parent, bg='#D0D0D0', height=2)
    
    # Main card frame
    card_frame = tk.Frame(
        parent,
        bg=COLORS['card'],
        relief='flat',
        bd=1,
        highlightbackground=COLORS['border'],
        highlightthickness=1
    )
    
    if title:
        title_frame = tk.Frame(card_frame, bg=COLORS['card'])
        title_frame.pack(fill='x', padx=padding, pady=(padding, 5))
        
        title_label = tk.Label(
            title_frame,
            text=title,
            font=("Segoe UI", 12, "bold"),
            bg=COLORS['card'],
            fg=COLORS['text']
        )
        title_label.pack(anchor='w')
        
        # Separator line
        separator = tk.Frame(title_frame, height=2, bg=COLORS['border'])
        separator.pack(fill='x', pady=(5, 0))
    
    return card_frame


def create_gui(
    client_name,
    other_drinks,
    oralet_flavors,
    refresh_rate_ms,
    callbacks,
):
    """
    Build and return the Tk root window. Stores key widgets as module-level globals for access from main.

    callbacks keys expected:
      - history_show_last_4_orders
      - settings_change_server_ip
      - settings_show_user_selection
      - note_view_server_note
      - frequent_show_frequent_orders
      - frequent_add_frequent_order
      - update_total_price
      - update_char_count
      - update_cart
      - delete_from_cart
      - clear_all_items
      - on_send
    """
    global root, cart, note_text, total_price_var, char_count_label, user_label
    global oralet_frame, oralet_option_menu, oralet_type_var, other_frame

    root = tk.Tk()
    root.title("Çay Ocağı Sipariş Sistemi - v2.0")
    root.geometry("1200x750")
    root.configure(bg=COLORS['background'])
    root.option_add('*tearOff', False)

    # Center window
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 1200) // 2
    y = (screen_height - 750) // 2
    root.geometry(f"1200x750+{x}+{y}")

    # Modern menu bar
    menubar = tk.Menu(root, bg=COLORS['card'], fg=COLORS['text'], font=("Segoe UI", 10))
    root.config(menu=menubar)

    # Menu items with icons (using Unicode symbols)
    history_menu = tk.Menu(menubar, tearoff=0, bg=COLORS['card'], fg=COLORS['text'], font=("Segoe UI", 10))
    menubar.add_cascade(label="📋 Geçmiş", menu=history_menu)
    history_menu.add_command(label="📊 Son 4 Siparişi Göster", command=callbacks["history_show_last_4_orders"])

    settings_menu = tk.Menu(menubar, tearoff=0, bg=COLORS['card'], fg=COLORS['text'], font=("Segoe UI", 10))
    menubar.add_cascade(label="⚙️ Ayarlar", menu=settings_menu)
    settings_menu.add_command(label="🌐 IP Değiştir", command=callbacks["settings_change_server_ip"])
    settings_menu.add_command(label="👤 Kullanıcı Değiştir", command=callbacks["settings_show_user_selection"])

    note_menu = tk.Menu(menubar, tearoff=0, bg=COLORS['card'], fg=COLORS['text'], font=("Segoe UI", 10))
    menubar.add_cascade(label="📝 Not", menu=note_menu)
    note_menu.add_command(label="📄 Sunucu Notunu Görüntüle", command=callbacks["note_view_server_note"])

    frequent_orders_menu = tk.Menu(menubar, tearoff=0, bg=COLORS['card'], fg=COLORS['text'], font=("Segoe UI", 10))
    menubar.add_cascade(label="⭐ Sık Siparişler", menu=frequent_orders_menu)
    frequent_orders_menu.add_command(label="📋 Sık Siparişleri Göster", command=callbacks["frequent_show_frequent_orders"])
    frequent_orders_menu.add_command(label="➕ Sık Sipariş Ekle", command=callbacks["frequent_add_frequent_order"])

    # Header with user info
    header_frame = tk.Frame(root, bg=COLORS['primary'], height=60)
    header_frame.pack(fill='x')
    header_frame.pack_propagate(False)

    # User info in header
    user_info_frame = tk.Frame(header_frame, bg=COLORS['primary'])
    user_info_frame.pack(side='right', padx=20, pady=15)

    user_label = tk.Label(
        user_info_frame,
        text=f"👤 {client_name or 'Kullanıcı Seçilmedi'}",
        font=("Segoe UI", 12, "bold"),
        bg=COLORS['primary'],
        fg='white'
    )
    user_label.pack()

    # App title in header
    title_label = tk.Label(
        header_frame,
        text="☕ Çay Ocağı Sipariş Sistemi",
        font=("Segoe UI", 18, "bold"),
        bg=COLORS['primary'],
        fg='white'
    )
    title_label.pack(side='left', padx=20, pady=15)

    # Main content area
    main_frame = tk.Frame(root, bg=COLORS['background'])
    main_frame.pack(fill='both', expand=True, padx=15, pady=15)

    # Left panel - Product selection (more compact)
    left_panel = tk.Frame(main_frame, bg=COLORS['background'])
    left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))

    # Products in a 2x2 grid layout
    products_grid = tk.Frame(left_panel, bg=COLORS['background'])
    products_grid.pack(fill='both', expand=True)

    # Configure grid weights for equal distribution
    products_grid.grid_rowconfigure(0, weight=1)
    products_grid.grid_rowconfigure(1, weight=1)
    products_grid.grid_columnconfigure(0, weight=1)
    products_grid.grid_columnconfigure(1, weight=1)

    # Tea section (top-left)
    tea_card = create_card_frame(products_grid, "🍵 Çay")
    tea_card.grid(row=0, column=0, padx=(0, 8), pady=(0, 8), sticky='nsew')

    tea_content = tk.Frame(tea_card, bg=COLORS['card'])
    tea_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    large_tea_var = tk.BooleanVar()
    
    # Compact tea controls
    tea_controls = tk.Frame(tea_content, bg=COLORS['card'])
    tea_controls.pack(pady=8)
    
    tk.Checkbutton(
        tea_controls,
        text="Büyük Boy",
        variable=large_tea_var,
        font=("Segoe UI", 9),
        bg=COLORS['card'],
        fg=COLORS['text'],
        selectcolor=COLORS['card'],
        activebackground=COLORS['card']
    ).pack()

    create_styled_button(
        tea_content,
        "🍵 Çay Ekle",
        lambda: callbacks["update_cart"]("Büyük Çay" if large_tea_var.get() else "Çay"),
        'primary',
        width=15
    ).pack()

    # Coffee section (top-right)
    coffee_card = create_card_frame(products_grid, "☕ Türk Kahvesi")
    coffee_card.grid(row=0, column=1, padx=(8, 0), pady=(0, 8), sticky='nsew')

    coffee_content = tk.Frame(coffee_card, bg=COLORS['card'])
    coffee_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    # Compact coffee controls
    coffee_type_var = tk.StringVar(value="sade")
    coffee_option_menu = create_option_menu(coffee_content, coffee_type_var, "sade", "orta", "şekerli")
    coffee_option_menu.pack(pady=5)

    # Coffee checkboxes in horizontal layout
    coffee_checks = tk.Frame(coffee_content, bg=COLORS['card'])
    coffee_checks.pack(pady=5)

    duble_coffee_var = tk.BooleanVar()
    duble_less_grounds_var = tk.BooleanVar()

    def update_coffee_checkboxes():
        if duble_less_grounds_var.get():
            duble_coffee_var.set(False)
        elif duble_coffee_var.get():
            duble_less_grounds_var.set(False)

    def create_coffee_order():
        coffee_type = coffee_type_var.get()
        if duble_less_grounds_var.get():
            return f"Duble Az Telveli Kahve ({coffee_type})"
        elif duble_coffee_var.get():
            return f"Duble Kahve ({coffee_type})"
        return f"Kahve ({coffee_type})"

    tk.Checkbutton(
        coffee_checks,
        text="Duble",
        variable=duble_coffee_var,
        font=("Segoe UI", 8),
        bg=COLORS['card'],
        fg=COLORS['text'],
        selectcolor=COLORS['card'],
        activebackground=COLORS['card'],
        command=update_coffee_checkboxes
    ).pack(side='left', padx=2)

    tk.Checkbutton(
        coffee_checks,
        text="Az Telveli",
        variable=duble_less_grounds_var,
        font=("Segoe UI", 8),
        bg=COLORS['card'],
        fg=COLORS['text'],
        selectcolor=COLORS['card'],
        activebackground=COLORS['card'],
        command=update_coffee_checkboxes
    ).pack(side='left', padx=2)

    create_styled_button(
        coffee_content,
        "☕ Kahve Ekle",
        lambda: callbacks["update_cart"](create_coffee_order()),
        'secondary',
        width=15
    ).pack(pady=5)

    # Oralet section (bottom-left)
    oralet_card = create_card_frame(products_grid, "🧃 Oralet")
    oralet_card.grid(row=1, column=0, padx=(0, 8), pady=(8, 0), sticky='nsew')
    globals()['oralet_frame'] = oralet_card

    oralet_content = tk.Frame(oralet_card, bg=COLORS['card'])
    oralet_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    oralet_type_var = tk.StringVar(value=oralet_flavors[0] if oralet_flavors else "")
    globals()['oralet_type_var'] = oralet_type_var
    oralet_option_menu = create_option_menu(oralet_content, oralet_type_var, *oralet_flavors)
    globals()['oralet_option_menu'] = oralet_option_menu
    oralet_option_menu.pack(pady=8)

    create_styled_button(
        oralet_content,
        "🧃 Oralet Ekle",
        lambda: callbacks["update_cart"](f"Oralet ({oralet_type_var.get()})"),
        'accent',
        width=15
    ).pack()

    # Other drinks section (bottom-right) - with scrollable area
    other_card = create_card_frame(products_grid, "🥤 Diğer İçecekler")
    other_card.grid(row=1, column=1, padx=(8, 0), pady=(8, 0), sticky='nsew')
    globals()['other_frame'] = other_card

    other_content = tk.Frame(other_card, bg=COLORS['card'])
    other_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    # Create canvas and scrollbar for other drinks
    other_canvas = tk.Canvas(other_content, bg=COLORS['card'], highlightthickness=0)
    other_scrollbar = tk.Scrollbar(other_content, orient="vertical", command=other_canvas.yview)
    other_scrollable_frame = tk.Frame(other_canvas, bg=COLORS['card'])

    other_scrollable_frame.bind(
        "<Configure>",
        lambda e: other_canvas.configure(scrollregion=other_canvas.bbox("all"))
    )

    other_canvas.create_window((0, 0), window=other_scrollable_frame, anchor="nw")
    other_canvas.configure(yscrollcommand=other_scrollbar.set)

    # Pack canvas and scrollbar
    other_canvas.pack(side="left", fill="both", expand=True)
    other_scrollbar.pack(side="right", fill="y")

    # Store the scrollable frame for dynamic updates
    globals()['other_scrollable_frame'] = other_scrollable_frame

    # Add other drinks as compact buttons
    for i, drink in enumerate(other_drinks):
        btn = create_styled_button(
            other_scrollable_frame,
            drink,
            lambda d=drink: callbacks["update_cart"](d),
            'light',
            width=18
        )
        btn.pack(pady=2, fill='x')

    # Bind mousewheel to canvas
    def _on_other_mousewheel(event):
        other_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    other_canvas.bind("<MouseWheel>", _on_other_mousewheel)

    # Right panel - Cart and order (more compact)
    right_panel = tk.Frame(main_frame, bg=COLORS['background'], width=400)
    right_panel.pack(side='right', fill='y', padx=(10, 0))
    right_panel.pack_propagate(False)

    # Cart section
    cart_card = create_card_frame(right_panel, "🛒 Sepetim")
    cart_card.pack(fill='both', expand=True, pady=(0, 10))

    cart_content = tk.Frame(cart_card, bg=COLORS['card'])
    cart_content.pack(fill='both', expand=True, padx=12, pady=(0, 12))

    # Cart listbox with custom styling
    cart = tk.Listbox(
        cart_content,
        font=("Segoe UI", 10),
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
    globals()['cart'] = cart
    cart.pack(fill='both', expand=True, pady=8)

    # Cart buttons (more compact)
    cart_buttons_frame = tk.Frame(cart_content, bg=COLORS['card'])
    cart_buttons_frame.pack(fill='x', pady=5)

    create_styled_button(
        cart_buttons_frame,
        "🗑️ Seçili Sil",
        callbacks["delete_from_cart"],
        'danger',
        width=12
    ).pack(side='left', padx=(0, 5))

    create_styled_button(
        cart_buttons_frame,
        "🗑️ Temizle",
        callbacks["clear_all_items"],
        'danger',
        width=12
    ).pack(side='right')

    # Note section (more compact)
    note_card = create_card_frame(right_panel, "📝 Sipariş Notu")
    note_card.pack(fill='x', pady=(0, 10))

    note_content = tk.Frame(note_card, bg=COLORS['card'])
    note_content.pack(fill='both', expand=True, padx=12, pady=(0, 12))

    note_text = tk.Text(
        note_content,
        height=3,
        font=("Segoe UI", 9),
        bg=COLORS['card'],
        fg=COLORS['text'],
        relief='flat',
        bd=1,
        highlightthickness=1,
        highlightcolor=COLORS['primary'],
        highlightbackground=COLORS['border'],
        wrap='word'
    )
    globals()['note_text'] = note_text
    note_text.pack(fill='both', expand=True, pady=5)
    note_text.bind('<KeyRelease>', callbacks["update_char_count"])

    char_count_label = tk.Label(
        note_content,
        text="Karakter: 0/120",
        font=("Segoe UI", 8),
        bg=COLORS['card'],
        fg=COLORS['text_light']
    )
    globals()['char_count_label'] = char_count_label
    char_count_label.pack(anchor='e')

    # Total and order section (more compact)
    order_card = create_card_frame(right_panel, "💰 Sipariş Özeti")
    order_card.pack(fill='x')

    order_content = tk.Frame(order_card, bg=COLORS['card'])
    order_content.pack(fill='both', expand=True, padx=12, pady=(0, 12))

    # Total price
    total_frame = tk.Frame(order_content, bg=COLORS['card'])
    total_frame.pack(fill='x', pady=10)

    tk.Label(
        total_frame,
        text="Toplam:",
        font=("Segoe UI", 12, "bold"),
        bg=COLORS['card'],
        fg=COLORS['text']
    ).pack(side='left')

    total_price_var = tk.StringVar(value="0.00 ₺")
    globals()['total_price_var'] = total_price_var
    
    total_price_label = tk.Label(
        total_frame,
        textvariable=total_price_var,
        font=("Segoe UI", 14, "bold"),
        bg=COLORS['card'],
        fg=COLORS['success']
    )
    total_price_label.pack(side='right')

    # Order button
    create_styled_button(
        order_content,
        "🚀 Sipariş Gönder",
        callbacks["on_send"],
        'success',
        width=20
    ).pack(pady=8, fill='x')

    def update_widgets():
        callbacks["update_total_price"]()
        callbacks["update_char_count"]()
        root.after(refresh_rate_ms, update_widgets)

    root.after(refresh_rate_ms, update_widgets)
    return root


