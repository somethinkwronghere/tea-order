# Advanced GUI optimizations and modern UX
import tkinter as tk
from tkinter import ttk
import threading
import time
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum

class AnimationType(Enum):
    FADE_IN = "fade_in"
    FADE_OUT = "fade_out"
    SLIDE_IN = "slide_in"
    SLIDE_OUT = "slide_out"
    BOUNCE = "bounce"

@dataclass
class ThemeConfig:
    primary_color: str = "#2E86AB"
    secondary_color: str = "#A23B72"
    accent_color: str = "#F18F01"
    success_color: str = "#28A745"
    warning_color: str = "#FFC107"
    danger_color: str = "#DC3545"
    background_color: str = "#F8F9FA"
    card_color: str = "#FFFFFF"
    text_color: str = "#212529"
    text_muted: str = "#6C757D"
    border_color: str = "#DEE2E6"

class ModernWidget:
    """Base class for modern styled widgets"""
    
    def __init__(self, theme: ThemeConfig):
        self.theme = theme
        self.animations = {}
    
    def create_card(self, parent: tk.Widget, title: str = None, padding: int = 15) -> tk.Frame:
        """Create modern card-style frame"""
        # Shadow effect frame
        shadow_frame = tk.Frame(parent, bg="#E0E0E0", height=2)
        
        # Main card frame
        card_frame = tk.Frame(
            parent,
            bg=self.theme.card_color,
            relief='flat',
            bd=0,
            highlightbackground=self.theme.border_color,
            highlightthickness=1
        )
        
        if title:
            self._add_card_header(card_frame, title, padding)
        
        return card_frame
    
    def _add_card_header(self, card_frame: tk.Frame, title: str, padding: int):
        """Add header to card"""
        header_frame = tk.Frame(card_frame, bg=self.theme.card_color)
        header_frame.pack(fill='x', padx=padding, pady=(padding, 5))
        
        title_label = tk.Label(
            header_frame,
            text=title,
            font=("Segoe UI", 12, "bold"),
            bg=self.theme.card_color,
            fg=self.theme.text_color
        )
        title_label.pack(anchor='w')
        
        # Separator
        separator = tk.Frame(header_frame, height=2, bg=self.theme.border_color)
        separator.pack(fill='x', pady=(5, 0))
    
    def create_button(self, parent: tk.Widget, text: str, command: Callable,
                     style: str = 'primary', width: int = None, height: int = None) -> tk.Button:
        """Create modern styled button with hover effects"""
        
        color_schemes = {
            'primary': {'bg': self.theme.primary_color, 'hover': '#1E5F7A'},
            'secondary': {'bg': self.theme.secondary_color, 'hover': '#7A2B52'},
            'success': {'bg': self.theme.success_color, 'hover': '#1E7E34'},
            'warning': {'bg': self.theme.warning_color, 'hover': '#E0A800'},
            'danger': {'bg': self.theme.danger_color, 'hover': '#C82333'},
            'light': {'bg': self.theme.card_color, 'hover': self.theme.border_color}
        }
        
        scheme = color_schemes.get(style, color_schemes['primary'])
        
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=scheme['bg'],
            fg='white' if style != 'light' else self.theme.text_color,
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
        """Add hover effect to widget"""
        def on_enter(e):
            widget.config(bg=hover_color)
        
        def on_leave(e):
            widget.config(bg=normal_color)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

class VirtualizedListbox:
    """High-performance virtualized listbox for large datasets"""
    
    def __init__(self, parent: tk.Widget, height: int = 10):
        self.parent = parent
        self.height = height
        self.data: List[str] = []
        self.visible_start = 0
        self.visible_end = height
        
        self._create_widgets()
        self._update_display()
    
    def _create_widgets(self):
        """Create listbox and scrollbar"""
        self.frame = tk.Frame(self.parent)
        
        self.listbox = tk.Listbox(
            self.frame,
            height=self.height,
            font=("Segoe UI", 10),
            selectmode=tk.SINGLE
        )
        
        self.scrollbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL)
        self.scrollbar.config(command=self._on_scroll)
        self.listbox.config(yscrollcommand=self.scrollbar.set)
        
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.listbox.bind('<MouseWheel>', self._on_mousewheel)
        self.listbox.bind('<Key>', self._on_key)
    
    def set_data(self, data: List[str]):
        """Set data for listbox"""
        self.data = data
        self._update_display()
        self._update_scrollbar()
    
    def append_data(self, item: str):
        """Append single item"""
        self.data.append(item)
        self._update_display()
        self._update_scrollbar()
    
    def remove_data(self, index: int):
        """Remove item by index"""
        if 0 <= index < len(self.data):
            del self.data[index]
            self._update_display()
            self._update_scrollbar()
    
    def clear_data(self):
        """Clear all data"""
        self.data.clear()
        self._update_display()
        self._update_scrollbar()
    
    def _update_display(self):
        """Update visible items in listbox"""
        self.listbox.delete(0, tk.END)
        
        visible_data = self.data[self.visible_start:self.visible_end]
        for item in visible_data:
            self.listbox.insert(tk.END, item)
    
    def _update_scrollbar(self):
        """Update scrollbar position"""
        if len(self.data) <= self.height:
            self.scrollbar.set(0, 1)
        else:
            top = self.visible_start / len(self.data)
            bottom = self.visible_end / len(self.data)
            self.scrollbar.set(top, bottom)
    
    def _on_scroll(self, *args):
        """Handle scrollbar events"""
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
        """Handle mouse wheel scrolling"""
        delta = -1 if event.delta > 0 else 1
        self._on_scroll('scroll', delta, 'units')
    
    def _on_key(self, event):
        """Handle keyboard navigation"""
        if event.keysym in ['Up', 'Down', 'Page_Up', 'Page_Down']:
            # Let default handling occur, then update view
            self.parent.after_idle(self._sync_selection)
    
    def _sync_selection(self):
        """Sync selection with virtual data"""
        selection = self.listbox.curselection()
        if selection:
            virtual_index = self.visible_start + selection[0]
            # Handle selection change
    
    def pack(self, **kwargs):
        """Pack the frame"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Grid the frame"""
        self.frame.grid(**kwargs)

class AnimationManager:
    """Smooth animations for GUI elements"""
    
    def __init__(self):
        self.active_animations: Dict[str, bool] = {}
    
    def fade_in(self, widget: tk.Widget, duration: float = 0.3, callback: Callable = None):
        """Fade in animation"""
        animation_id = f"fade_in_{id(widget)}"
        if animation_id in self.active_animations:
            return
        
        self.active_animations[animation_id] = True
        
        def animate(step: int = 0):
            if not self.active_animations.get(animation_id, False):
                return
            
            progress = step / 30  # 30 steps
            if progress >= 1.0:
                progress = 1.0
                self.active_animations[animation_id] = False
                if callback:
                    callback()
            
            # Simulate fade by adjusting relief and colors
            try:
                if hasattr(widget, 'config'):
                    alpha = int(255 * progress)
                    # This is a simplified fade - real implementation would need PIL
                    widget.config(state='normal' if progress > 0.5 else 'disabled')
                
                if progress < 1.0:
                    widget.after(int(duration * 1000 / 30), lambda: animate(step + 1))
            except tk.TclError:
                self.active_animations[animation_id] = False
        
        animate()
    
    def slide_in(self, widget: tk.Widget, direction: str = 'left', duration: float = 0.3):
        """Slide in animation"""
        animation_id = f"slide_in_{id(widget)}"
        if animation_id in self.active_animations:
            return
        
        self.active_animations[animation_id] = True
        
        # Get original position
        original_x = widget.winfo_x()
        original_y = widget.winfo_y()
        
        # Calculate start position
        if direction == 'left':
            start_x = original_x - widget.winfo_width()
            start_y = original_y
        elif direction == 'right':
            start_x = original_x + widget.winfo_width()
            start_y = original_y
        elif direction == 'top':
            start_x = original_x
            start_y = original_y - widget.winfo_height()
        else:  # bottom
            start_x = original_x
            start_y = original_y + widget.winfo_height()
        
        def animate(step: int = 0):
            if not self.active_animations.get(animation_id, False):
                return
            
            progress = step / 30
            if progress >= 1.0:
                progress = 1.0
                self.active_animations[animation_id] = False
            
            # Easing function (ease-out)
            eased_progress = 1 - (1 - progress) ** 3
            
            current_x = start_x + (original_x - start_x) * eased_progress
            current_y = start_y + (original_y - start_y) * eased_progress
            
            try:
                widget.place(x=current_x, y=current_y)
                
                if progress < 1.0:
                    widget.after(int(duration * 1000 / 30), lambda: animate(step + 1))
            except tk.TclError:
                self.active_animations[animation_id] = False
        
        widget.place(x=start_x, y=start_y)
        animate()
    
    def stop_animation(self, widget: tk.Widget, animation_type: str):
        """Stop specific animation"""
        animation_id = f"{animation_type}_{id(widget)}"
        self.active_animations[animation_id] = False

class ProgressiveLoader:
    """Progressive loading for heavy UI operations"""
    
    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self.loading_widgets: List[tk.Widget] = []
        self.load_queue: List[Callable] = []
        self.loading = False
    
    def add_load_task(self, task: Callable):
        """Add task to loading queue"""
        self.load_queue.append(task)
    
    def start_loading(self, show_progress: bool = True):
        """Start progressive loading"""
        if self.loading:
            return
        
        self.loading = True
        
        if show_progress:
            self._show_loading_indicator()
        
        self._process_queue()
    
    def _show_loading_indicator(self):
        """Show loading spinner/progress"""
        self.loading_frame = tk.Frame(self.parent, bg='white')
        self.loading_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        self.progress = ttk.Progressbar(
            self.loading_frame,
            mode='indeterminate',
            length=200
        )
        self.progress.pack(pady=10)
        self.progress.start()
        
        self.loading_label = tk.Label(
            self.loading_frame,
            text="Yükleniyor...",
            font=("Segoe UI", 10),
            bg='white'
        )
        self.loading_label.pack()
    
    def _process_queue(self):
        """Process loading queue progressively"""
        if not self.load_queue or not self.loading:
            self._finish_loading()
            return
        
        task = self.load_queue.pop(0)
        
        def run_task():
            try:
                task()
            except Exception as e:
                print(f"Loading task error: {e}")
            
            # Schedule next task
            self.parent.after(10, self._process_queue)
        
        # Run task in next event loop iteration
        self.parent.after(1, run_task)
    
    def _finish_loading(self):
        """Finish loading process"""
        self.loading = False
        
        if hasattr(self, 'loading_frame'):
            self.progress.stop()
            self.loading_frame.destroy()

class OptimizedCartView:
    """Optimized cart view with virtual scrolling and animations"""
    
    def __init__(self, parent: tk.Widget, theme: ThemeConfig):
        self.parent = parent
        self.theme = theme
        self.modern_widget = ModernWidget(theme)
        self.animation_manager = AnimationManager()
        
        self.cart_data: List[Dict[str, Any]] = []
        self.total_price = 0.0
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create optimized cart widgets"""
        # Main cart card
        self.cart_card = self.modern_widget.create_card(self.parent, "🛒 Sepetim")
        self.cart_card.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Cart content
        cart_content = tk.Frame(self.cart_card, bg=self.theme.card_color)
        cart_content.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Virtualized listbox for cart items
        self.cart_list = VirtualizedListbox(cart_content, height=8)
        self.cart_list.pack(fill='both', expand=True, pady=10)
        
        # Action buttons
        self._create_action_buttons(cart_content)
        
        # Total display
        self._create_total_display(cart_content)
    
    def _create_action_buttons(self, parent: tk.Widget):
        """Create cart action buttons"""
        button_frame = tk.Frame(parent, bg=self.theme.card_color)
        button_frame.pack(fill='x', pady=10)
        
        self.remove_btn = self.modern_widget.create_button(
            button_frame, "🗑️ Seçili Sil", self._remove_selected, 'danger', width=12
        )
        self.remove_btn.pack(side='left', padx=(0, 5))
        
        self.clear_btn = self.modern_widget.create_button(
            button_frame, "🗑️ Temizle", self._clear_cart, 'danger', width=12
        )
        self.clear_btn.pack(side='right')
        
        self.undo_btn = self.modern_widget.create_button(
            button_frame, "↶ Geri Al", self._undo_action, 'secondary', width=12
        )
        self.undo_btn.pack(side='left', padx=5)
    
    def _create_total_display(self, parent: tk.Widget):
        """Create total price display"""
        total_frame = tk.Frame(parent, bg=self.theme.card_color)
        total_frame.pack(fill='x', pady=10)
        
        tk.Label(
            total_frame,
            text="Toplam:",
            font=("Segoe UI", 12, "bold"),
            bg=self.theme.card_color,
            fg=self.theme.text_color
        ).pack(side='left')
        
        self.total_label = tk.Label(
            total_frame,
            text="0.00 ₺",
            font=("Segoe UI", 14, "bold"),
            bg=self.theme.card_color,
            fg=self.theme.success_color
        )
        self.total_label.pack(side='right')
    
    def add_item(self, name: str, price: float, quantity: int = 1):
        """Add item to cart with animation"""
        # Find existing item
        for item in self.cart_data:
            if item['name'] == name:
                item['quantity'] += quantity
                break
        else:
            # Add new item
            self.cart_data.append({
                'name': name,
                'price': price,
                'quantity': quantity
            })
        
        self._update_display()
        self._animate_add_item()
    
    def remove_item(self, name: str):
        """Remove item from cart"""
        self.cart_data = [item for item in self.cart_data if item['name'] != name]
        self._update_display()
    
    def clear_cart(self):
        """Clear all items"""
        self.cart_data.clear()
        self._update_display()
    
    def _update_display(self):
        """Update cart display efficiently"""
        # Update list data
        display_items = [
            f"{item['quantity']} x {item['name']}"
            for item in self.cart_data
        ]
        self.cart_list.set_data(display_items)
        
        # Update total
        self.total_price = sum(item['price'] * item['quantity'] for item in self.cart_data)
        self.total_label.config(text=f"{self.total_price:.2f} ₺")
    
    def _animate_add_item(self):
        """Animate item addition"""
        # Flash total label
        original_bg = self.total_label.cget('bg')
        self.total_label.config(bg=self.theme.success_color)
        self.parent.after(200, lambda: self.total_label.config(bg=original_bg))
    
    def _remove_selected(self):
        """Remove selected item"""
        # Implementation depends on selection handling
        pass
    
    def _clear_cart(self):
        """Clear cart with confirmation"""
        if self.cart_data:
            # Add confirmation dialog
            self.clear_cart()
    
    def _undo_action(self):
        """Undo last action"""
        # Implementation depends on command pattern
        pass

# Usage example:
def create_optimized_gui():
    """Create optimized GUI with all improvements"""
    root = tk.Tk()
    root.title("Modern Çay Ocağı Sistemi")
    root.geometry("1200x800")
    
    # Apply theme
    theme = ThemeConfig()
    root.configure(bg=theme.background_color)
    
    # Create optimized cart view
    cart_view = OptimizedCartView(root, theme)
    
    # Add some test data
    cart_view.add_item("Çay", 1.0, 2)
    cart_view.add_item("Kahve", 4.0, 1)
    
    return root, cart_view