# Optimized Server Configuration
import os
from dataclasses import dataclass, field
from typing import Dict, Any, List
from pathlib import Path

@dataclass
class ServerConfig:
    # Network settings
    server_port: int = 12345
    max_connections: int = 50
    connection_timeout: int = 30
    
    # File paths
    data_directory: str = "./server_data"
    prices_file: str = "prices.json"
    stock_file: str = "stock.json"
    computers_file: str = "computers.json"
    colors_file: str = "colors.json"
    font_settings_file: str = "font_settings.json"
    menu_file: str = "menu.json"
    flavors_file: str = "oralet_flavors.json"
    order_log_file: str = "siparisler_server.jsonl"
    server_note_file: str = "server_note.json"
    
    # Sound settings
    sound_file: str = r"C:\Users\GSB\Desktop\boop.mp3"
    sound_enabled: bool = True
    
    # Cache settings
    cache_timeout: int = 300
    max_orders: int = 100
    
    # Default font settings
    default_font_settings: Dict[str, int] = field(default_factory=lambda: {
        "CLIENT_NAME_SIZE": 18,
        "DATE_SIZE": 10,
        "ORDER_SIZE": 14,
        "NOTE_SIZE": 12,
        "PRICE_SIZE": 14,
    })
    
    # Default data
    default_prices: Dict[str, float] = field(default_factory=lambda: {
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
        "Kış Çayı": 1
    })
    
    default_computers: List[str] = field(default_factory=lambda: [
        "-100- ÖZEL KALEM -100-",
        "-101- SEKRETER -101-",
        "-103- EVRAK KAYIT/SANTRAL -103-",
        "-104- SPOR FAALİYETLERİ ŞUBE MD. -104-",
        "-106- DESTEK HİZMETLER -106-",
        "-107- GÜVENLİK -107-",
        "-108- İŞLETMELER BİRİMİ -108-",
        "-109- PERSONEL ŞUBE BİRİMİ -109-",
        "-110- MUHASEBE -110-",
        "-111- PERSONEL ŞUBE BİRİMİ -111-",
        "-112- SPOR KULÜPLERİ -112-",
        "-113- BİLGİ İŞLEM -113-",
        "-114- SİCİL LİSANS -114-",
        "-115- MÜHENDİSLER -115-",
        "-116- DESTEK HİZMET ARAÇLAR -116-",
        "-117- ÇAY OCAĞI (1.2.3.KAT) -117-",
        "-118- SİVİL SAVUNMA -118-",
        "-119- PERSONEL ŞUBE BİRİMİ -119-",
        "-120- PERSONEL ŞUBE MD. -120-",
        "-121- MALİ İŞLER ŞUBE MD. -121-",
        "-122- ÇAY OCAĞI (4.5.KAT ) -122-",
        "-123- SATIN ALMA ŞUBE MD. -123-",
        "-125- DESTEK HİZ. ŞUBE MD -125-",
        "-126- GENÇLİK FAALİYETLERİ ŞUBE MD. -126-",
        "-127- EĞİTİM ŞUBE BİRİMİ -127-",
        "-128- EĞİTİM ŞUBE MD. -128-",
        "-129- ÖZEL YURTLAR -129-",
        "-130- YETENEK TARAMASI -130-",
        "-131- SPOR TESİSLERİ ŞUBE MD. -131-",
        "-132- ÖZEL BARINMA ŞUBE MD. -132-",
        "-133- ÖZEL SPOR TESİSLERİ -133-",
        "-134- YATIRIM İNŞAAT ŞUBE MD. -134-",
        "-135- SPOR TAHAKKUK -135-",
        "-136- ÖĞRENCİ İŞLERİ -136-",
        "-137- SPOR DEĞ.VE TAKİP -137-",
        "-138- HUKUK BİRİMİ MEMUR -138-",
        "-139- DESTEK HİZMETLER -139-",
        "-140- İŞLETMELER ŞB.MD. -140-",
        "-141- BASIN BİRİMİ -141-",
        "-142- GENÇLİK FAALİYETLERİ -142-",
        "-143- İHALE VE SATINALMA -143-",
        "-144- YATIRIM İNŞAAT -144-",
        "-145- SPOR SERVİSİ -145-",
        "-146- AVUKAT -146-",
        "-147- FUTBOL ÖDEMELERİ -147-",
    ])
    
    default_other_drinks: List[str] = field(default_factory=lambda: [
        "Meyveli Madensuyu",
        "Madensuyu", 
        "Sıcak Su",
        "Su",
        "Kış Çayı",
        "Ihlamur",
        "Büyük Ihlamur",
    ])
    
    default_oralet_flavors: List[str] = field(default_factory=lambda: [
        "portakal",
        "kuşburnu",
        "elma",
        "kiwi",
        "karadut",
        "atom",
    ])

# Global config instance
server_config = ServerConfig()

def ensure_data_directory():
    """Ensure server data directory exists"""
    Path(server_config.data_directory).mkdir(parents=True, exist_ok=True)

def get_file_path(filename: str) -> str:
    """Get full path for a data file"""
    return os.path.join(server_config.data_directory, filename)