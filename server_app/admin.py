import json
import tkinter as tk
from tkinter import messagebox, simpledialog

from .config import PRICES_FILE, STOCK_FILE, MENU_FILE, FLAVORS_FILE


def load_prices(product_prices):
    try:
        with open(PRICES_FILE, 'r', encoding='utf-8') as f:
            product_prices.update(json.load(f))
        print("Fiyatlar başarıyla yüklendi")
    except FileNotFoundError:
        print("Fiyat dosyası bulunamadı, varsayılan fiyatlar kullanılacak")
        save_prices(product_prices)
    except Exception as e:
        print(f"Fiyatlar yüklenirken hata: {e}")


def save_prices(product_prices):
    try:
        with open(PRICES_FILE, 'w', encoding='utf-8') as f:
            json.dump(product_prices, f, indent=4, ensure_ascii=False)
        print("Fiyatlar başarıyla kaydedildi")
    except Exception as e:
        print(f"Fiyatlar kaydedilirken hata: {e}")



def load_stock(product_stock):
    try:
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            loaded_stock = json.load(f)
        # Varsayılan anahtarları koruyup disktekilerle güncelle
        merged_stock = dict(product_stock)
        merged_stock.update(loaded_stock)
        product_stock.clear()
        product_stock.update(merged_stock)
        # Yeni anahtarlar oluştuysa dosyaya geri yaz
        save_stock(product_stock)
        print("Stok durumu başarıyla yüklendi")
    except FileNotFoundError:
        print("Stok dosyası bulunamadı, varsayılan stoklar kullanılacak")
        save_stock(product_stock)
    except Exception as e:
        print(f"Stok yüklenirken hata: {e}")


def save_stock(product_stock):
    try:
        with open(STOCK_FILE, 'w', encoding='utf-8') as f:
            json.dump(product_stock, f, indent=4, ensure_ascii=False)
        print("Stok durumu başarıyla kaydedildi")
    except Exception as e:
        print(f"Stok kaydedilirken hata: {e}")


def load_menu(default_menu):
    try:
        with open(MENU_FILE, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        if not isinstance(loaded, dict) or 'other_drinks' not in loaded:
            raise ValueError('menu.json formatı: {"other_drinks": [..]} olmalı')
        # default ile birleştir, sırayı koru
        result = list(dict.fromkeys(loaded.get('other_drinks', []) or default_menu))
        return result
    except FileNotFoundError:
        save_menu({'other_drinks': default_menu})
        return list(default_menu)
    except Exception as e:
        print(f"Menü yüklenirken hata: {e}")
        return list(default_menu)


def save_menu(menu_data):
    try:
        with open(MENU_FILE, 'w', encoding='utf-8') as f:
            json.dump(menu_data, f, indent=4, ensure_ascii=False)
        print("Menü kaydedildi")
    except Exception as e:
        print(f"Menü kaydedilirken hata: {e}")


def load_flavors(default_flavors):
    try:
        with open(FLAVORS_FILE, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        if not isinstance(loaded, list):
            raise ValueError('oralet_flavors.json formatı liste olmalı')
        return list(dict.fromkeys(loaded or default_flavors))
    except FileNotFoundError:
        save_flavors(default_flavors)
        return list(default_flavors)
    except Exception as e:
        print(f"Aroma yüklenirken hata: {e}")
        return list(default_flavors)


def save_flavors(flavors):
    try:
        with open(FLAVORS_FILE, 'w', encoding='utf-8') as f:
            json.dump(flavors, f, indent=4, ensure_ascii=False)
        print("Aromalar kaydedildi")
    except Exception as e:
        print(f"Aromalar kaydedilirken hata: {e}")

