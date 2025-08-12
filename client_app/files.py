import os
import json


def ensure_install_tree(install_dir, files_with_defaults):
    """Ensure install directory and required files exist with defaults.

    files_with_defaults: dict[path -> default_content]
    """
    if not os.path.exists(install_dir):
        try:
            os.makedirs(install_dir)
            print(f"Kurulum klasörü oluşturuldu: {install_dir}")
        except Exception as e:
            print(f"Klasör oluşturma hatası: {e}")
            # Fallback to script directory
            install_dir = os.path.dirname(os.path.abspath(__file__))

    for file_path, default_content in files_with_defaults.items():
        if not os.path.exists(file_path):
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(default_content, f, ensure_ascii=False, indent=4)
                print(f"Dosya oluşturuldu: {file_path}")
            except Exception as e:
                print(f"Dosya oluşturma hatası ({file_path}): {e}")


def ensure_client_order_log(log_path):
    """Ensure JSON Lines log file exists."""
    try:
        if not os.path.exists(log_path):
            open(log_path, 'a', encoding='utf-8').close()
            print(f"JSONL dosyası oluşturuldu: {log_path}")
    except Exception as e:
        print(f"JSONL dosyası oluşturma hatası: {e}")


def append_client_order_event(log_path, event):
    try:
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
        print(f"Sipariş JSONL'e kaydedildi: {log_path}")
    except Exception as e:
        print(f"JSONL'e kaydetme hatası: {e}")


