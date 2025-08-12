import json
from tkinter import messagebox


def load_user_config(user_config_path):
    """Load user config, return user_name or None.

    Returns: str | None
    """
    try:
        with open(user_config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return config.get('user_name')
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Kullanıcı yapılandırması yüklenirken hata: {e}")
        return None


def save_user_config(user_config_path, user_name):
    """Persist user_name into config file. Returns True/False."""
    try:
        with open(user_config_path, 'w', encoding='utf-8') as f:
            json.dump({'user_name': user_name}, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print(f"Kullanıcı yapılandırması kaydedilirken hata: {e}")
        try:
            messagebox.showerror("Hata", f"Kullanıcı yapılandırması kaydedilirken bir hata oluştu: {e}")
        except Exception:
            pass
        return False


