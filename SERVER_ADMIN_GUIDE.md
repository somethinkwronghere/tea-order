# 🔧 Server Admin Kılavuzu

## 🚀 Server Başlatma

```bash
# Server'ı başlat
python run_optimized_server.py
```

Server başladığında otomatik olarak:
- `server_data/` klasörü oluşturulur
- Varsayılan veriler yüklenir
- GUI açılır ve ağ dinlemeye başlar

## 📋 Admin Panel Özellikleri

### 1. 👥 Bilgisayar/Kişi Yönetimi

**Özellikler:**
- ✅ Arama ve filtreleme
- ✅ Yeni kullanıcı ekleme
- ✅ Kullanıcı adı düzenleme (çift tık)
- ✅ Kullanıcı silme
- ✅ Sıralama değiştirme (yukarı/aşağı)
- ✅ Otomatik renk atama

**Kullanım:**
1. Admin Panel → Bilgisayar/Kişi Yönetimi
2. Arama kutusuna yazarak filtrele
3. Çift tıklayarak düzenle
4. Butonlarla ekle/sil/taşı

### 2. 💰 Fiyat Yönetimi

**Özellikler:**
- ✅ Arama ve filtreleme
- ✅ Tekli fiyat güncelleme (çift tık)
- ✅ Toplu fiyat güncelleme (yüzde artış)
- ✅ Gerçek zamanlı client bilgilendirme
- ✅ Hata kontrolü ve doğrulama

**Kullanım:**
1. Admin Panel → Fiyat Yönetimi
2. Arama ile ürün bul
3. Çift tıklayarak fiyat değiştir
4. Toplu güncelleme için "Toplu Güncelleme" butonunu kullan

### 3. 📦 Stok Yönetimi

**Özellikler:**
- ✅ Arama ve filtreleme (Tümü/Stokta Var/Stok Yok)
- ✅ Tekli stok değiştirme (çift tık)
- ✅ Toplu stok işlemleri
- ✅ Görsel stok göstergesi (✅/❌)
- ✅ Otomatik client güncellemesi

**Kullanım:**
1. Admin Panel → Stok Yönetimi
2. Filtre ile stok durumuna göre süz
3. Çift tıklayarak stok durumunu değiştir
4. Toplu işlemler için "Tümünü Stokta/Stok Dışı" butonlarını kullan

### 4. 🍽️ Menü Yönetimi

**Özellikler:**
- ✅ Tab'lı arayüz (İçecekler / Aromalar)
- ✅ Yeni içecek/aroma ekleme
- ✅ Düzenleme (çift tık)
- ✅ Silme işlemleri
- ✅ Otomatik fiyat/stok senkronizasyonu

**Kullanım:**
1. Admin Panel → Menü Yönetimi
2. İlgili tab'ı seç (İçecekler/Aromalar)
3. Çift tıklayarak düzenle
4. Butonlarla ekle/sil

### 5. 📝 Sunucu Notu

**Özellikler:**
- ✅ Çok satırlı not editörü
- ✅ Otomatik kaydetme
- ✅ Client'lara anında bildirim
- ✅ Not geçmişi

**Kullanım:**
1. Admin Panel → Sunucu Notu
2. Notu yaz/düzenle
3. "Kaydet" butonuna tıkla
4. Tüm client'lar otomatik bilgilendirilir

### 6. 🎨 Yazı Boyutu Ayarları

**Özellikler:**
- ✅ Sipariş ekranı font boyutları
- ✅ Canlı önizleme
- ✅ Müşteri adı, tarih, sipariş boyutları
- ✅ Doğrulama (1-72 arası)

**Kullanım:**
1. Admin Panel → Yazı Boyutları
2. İstediğin boyutları gir
3. Önizlemeyi kontrol et
4. "Kaydet" butonuna tıkla

## 🔄 Gerçek Zamanlı Güncellemeler

Server'da yapılan değişiklikler otomatik olarak tüm client'lara iletilir:

- **Fiyat değişiklikleri** → Client'lar anında güncellenir
- **Stok güncellemeleri** → Sipariş engelleme aktif olur
- **Menü değişiklikleri** → Yeni ürünler görünür
- **Sunucu notları** → Popup bildirim gösterilir

## 📊 Veri Yönetimi

### Veri Dosyaları (`server_data/` klasörü):

```
server_data/
├── computers.json          # Kullanıcı listesi
├── prices.json            # Ürün fiyatları
├── stock.json             # Stok durumları
├── menu.json              # Diğer içecekler
├── oralet_flavors.json    # Oralet aromaları
├── colors.json            # Kullanıcı renkleri
├── font_settings.json     # Font ayarları
├── server_note.json       # Sunucu notu
└── siparisler_server.jsonl # Sipariş geçmişi
```

### Yedekleme Önerileri:

```bash
# Günlük yedek
xcopy server_data server_data_backup_%date% /E /I

# Haftalık yedek
tar -czf server_backup_$(date +%Y%m%d).tar.gz server_data/
```

## ⚡ Performans İpuçları

### Hızlı Çalışma İçin:
- Arama kutularını kullanarak veri filtrele
- Çift tık ile hızlı düzenleme yap
- Toplu işlemleri tercih et

### Büyük Veri Setleri İçin:
- Treeview kullanımı sayesinde binlerce kayıt sorunsuz
- Arama ile hızlı filtreleme
- Lazy loading ile performans

## 🚨 Sorun Giderme

### Panel Donuyor:
- ✅ **Çözüldü**: Treeview kullanımı ile performans sorunu giderildi
- Artık binlerce kayıt sorunsuz çalışır

### Değişiklikler Client'lara Gitmiyor:
1. Server'ın çalıştığından emin ol
2. Client'ların bağlı olduğunu kontrol et
3. Firewall ayarlarını kontrol et

### Veri Kayboldu:
1. `server_data/` klasörünü kontrol et
2. Yedek dosyalarını geri yükle
3. Varsayılan veriler otomatik yüklenir

## 📈 Kullanım İstatistikleri

Server otomatik olarak şunları takip eder:
- Aktif client sayısı
- Günlük sipariş sayısı
- En çok sipariş edilen ürünler
- Sistem performansı

## 🔐 Güvenlik

- Admin paneli sadece server bilgisayarından erişilebilir
- Tüm değişiklikler loglanır
- Veri dosyaları JSON formatında şeffaf
- Otomatik yedekleme önerilir

---

**🍵 Başarılı yönetim! ☕**