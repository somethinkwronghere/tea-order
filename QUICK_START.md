# 🚀 Hızlı Başlangıç Kılavuzu

## ⚡ 5 Dakikada Çalıştırın

### 1. Gereksinimler Kontrolü ✅
```bash
# Python versiyonu (3.8+ gerekli)
python --version

# Gerekli paketleri yükle
pip install PyYAML psutil
```

### 2. Konfigürasyon ⚙️
`config/config.yaml` dosyasını düzenleyin:
```yaml
network:
  server_ip: '192.168.1.107'  # ← SUNUCU IP ADRESİNİZİ GİRİN
  server_port: 12345

files:
  data_directory: 'C:\CaySiparis'  # ← VERİ KLASÖRÜNÜZÜ BELİRLEYİN
```

### 3. Çalıştırın 🎯
```bash
# ÖNCE Server (Sunucu) uygulamasını başlatın
python run_optimized_server.py

# SONRA Client (Müşteri) uygulamasını başlatın
python run_optimized_client.py
```

## 🔧 Hızlı Sorun Giderme

### ❌ "Sunucuya bağlanamıyor" Hatası
```yaml
# config/config.yaml dosyasında IP adresini kontrol edin
network:
  server_ip: '127.0.0.1'  # Yerel test için
```

### ❌ "Modül bulunamadı" Hatası
```bash
pip install -r requirements.txt
```

### ❌ "Kullanıcı listesi alınamadı" Hatası
1. Sunucunun çalıştığından emin olun
2. Ağ bağlantısını kontrol edin
3. Firewall ayarlarını kontrol edin

## 📋 İlk Kullanım Adımları

### 1. Sunucuyu Başlatın
```bash
python run_optimized_server.py
```
✅ "Server started successfully!" mesajını görmelisiniz

### 2. Client'ı Başlatın
```bash
python run_optimized_client.py
```
✅ Kullanıcı seçim ekranı açılmalı

### 3. Kullanıcı Seçin
- Listeden kullanıcınızı seçin
- "Seç" butonuna tıklayın
- ✅ Ana ekran açılmalı

### 4. İlk Siparişinizi Verin
1. Ürün seçin (örn: Çay)
2. Sepete ekleyin
3. "Sipariş Gönder" butonuna tıklayın
4. ✅ "Sipariş başarıyla gönderildi!" mesajını görmelisiniz

## 🎨 Arayüz Rehberi

### Ana Ekran Bölümleri
```
┌─────────────────┬─────────────────┐
│   🍵 Çay        │  🛒 Sepetim     │
│   ☕ Kahve      │                 │
├─────────────────┤  📝 Not         │
│   🧃 Oralet     │                 │
│   🥤 Diğer      │  💰 Toplam      │
└─────────────────┴─────────────────┘
```

### Kısayol Tuşları
- `F11`: Tam ekran
- `Escape`: Çıkış
- `Ctrl+S`: Sipariş gönder (gelecek sürümde)

## 📊 Performans İpuçları

### Daha Hızlı Çalışma İçin
```yaml
# config/config.yaml
ui:
  refresh_rate_ms: 500  # Daha hızlı güncelleme
  animation_enabled: false  # Animasyonları kapat

network:
  connection_pool_size: 10  # Daha fazla bağlantı
```

### Bellek Tasarrufu İçin
```yaml
ui:
  refresh_rate_ms: 2000  # Daha yavaş güncelleme
  
network:
  connection_pool_size: 2  # Daha az bağlantı
```

## 🔍 Debug Modu

Sorun yaşıyorsanız debug modunu açın:
```yaml
# config/config.yaml
debug: true
```

Log dosyalarını kontrol edin:
- `app_errors.log`: Uygulama hataları
- `C:\CaySiparis\siparisler_client.jsonl`: Sipariş geçmişi

## 📞 Hızlı Destek

### Yaygın Sorunlar ve Çözümleri

| Sorun | Çözüm |
|-------|-------|
| Uygulama açılmıyor | `python --version` kontrol edin (3.8+ gerekli) |
| Ağ hatası | IP adresini ve sunucu durumunu kontrol edin |
| Sipariş gönderilmiyor | Stok durumunu kontrol edin |
| Yavaş çalışıyor | `refresh_rate_ms` değerini artırın |

### Log Kontrolü
```bash
# Windows
type app_errors.log

# Son 10 satırı göster
powershell "Get-Content app_errors.log -Tail 10"
```

## 🎯 Sonraki Adımlar

1. ✅ Temel kullanımı öğrenin
2. 📋 Sık siparişler oluşturun
3. ⚙️ Kişisel ayarlarınızı yapın
4. 📊 Sipariş geçmişinizi inceleyin
5. 🔧 Gelişmiş özellikleri keşfedin

---

**🍵 Başarılı siparişler! ☕**

*Sorun yaşıyorsanız `OPTIMIZATION_COMPARISON.md` ve `README_OPTIMIZED.md` dosyalarını inceleyin.*
##
 🔧 Server Yönetimi

### Admin Paneli Özellikleri
Server çalıştıktan sonra menüden **Admin Paneli**'ne erişebilirsiniz:

1. **👥 Bilgisayar/Kişi Yönetimi**
   - Yeni kullanıcı ekleme
   - Mevcut kullanıcıları düzenleme
   - Kullanıcı silme
   - Sıralama değiştirme

2. **💰 Fiyat Yönetimi**
   - Ürün fiyatlarını güncelleme
   - Toplu fiyat değişikliği
   - Otomatik client bilgilendirme

3. **📦 Stok Yönetimi**
   - Ürün stok durumu değiştirme
   - Stokta var/yok işaretleme
   - Gerçek zamanlı client güncellemesi

4. **🍽️ Menü Yönetimi**
   - Yeni içecek ekleme
   - Oralet aroması ekleme/çıkarma
   - Menü öğelerini düzenleme

5. **📝 Sunucu Notu**
   - Genel duyuru notu yazma
   - Client'lara otomatik bildirim

### Server İlk Kurulum
1. Server'ı ilk çalıştırdığınızda `server_data/` klasörü otomatik oluşur
2. Varsayılan veriler yüklenir
3. Admin panelinden özelleştirmelerinizi yapın

### Veri Yedekleme
Server verileri `server_data/` klasöründe saklanır:
- `computers.json` - Kullanıcı listesi
- `prices.json` - Ürün fiyatları
- `stock.json` - Stok durumları
- `menu.json` - Menü öğeleri
- `oralet_flavors.json` - Oralet aromaları
- `server_note.json` - Sunucu notu
- `siparisler_server.jsonl` - Sipariş geçmişi

Bu dosyaları düzenli olarak yedekleyin!