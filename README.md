# Asil Saat E-Ticaret Sitesi - Flask + MySQL Versiyonu

Bu proje, statik HTML saat satış sitesini dinamik bir Flask web uygulamasına dönüştürmek için oluşturulmuştur.

## 📁 Proje Yapısı

```
saat-sitesi-flask/
├── static/
│   ├── css/
│   │   └── style.css          # Ana CSS dosyası
│   └── images/                # Statik görsel dosyaları
├── templates/
│   ├── layout.html            # Ana şablon dosyası
│   ├── index.html            # Anasayfa
│   ├── product_detail.html   # Ürün detay sayfası
│   ├── cart.html             # Sepet sayfası
│   └── checkout.html         # Ödeme sayfası
├── app.py                    # Ana Flask uygulaması
├── requirements.txt          # Python bağımlılıkları
├── database_setup.sql        # MySQL veritabanı kurulum scripti
└── README.md                 # Bu dosya
```

## 🚀 Kurulum Adımları

### 1. Python Bağımlılıklarını Kurun

```bash
pip install -r requirements.txt
```

### 2. MySQL Veritabanını Kurun

1. MySQL sunucunuzda `database_setup.sql` dosyasını çalıştırın
2. Bu script `saat_sitesi` veritabanını ve `products` tablosunu oluşturacak
3. 12 adet saat ürününü tabloya ekleyecek

### 3. Veritabanı Bağlantısını Yapılandırın

`app.py` dosyasında aşağıdaki satırları kendi MySQL ayarlarınıza göre güncelleyin:

```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'        # Kendi kullanıcı adınız
app.config['MYSQL_PASSWORD'] = ''        # Kendi şifreniz
app.config['MYSQL_DATABASE'] = 'saat_sitesi'
```

### 4. Uygulamayı Çalıştırın

```bash
python app.py
```

Uygulama `http://127.0.0.1:5000/` adresinde çalışmaya başlayacak.

## 📱 Özellikler

- ✅ **Dinamik Ürün Listesi**: MySQL'den çekilen ürünler
- ✅ **Ürün Detay Sayfası**: Her ürün için ayrı detay sayfası
- ✅ **Sepet Sistemi**: Session tabanlı sepet yönetimi
- ✅ **Responsive Tasarım**: Mobil uyumlu arayüz
- ✅ **AJAX Sepet İşlemleri**: Sayfa yenilemeden sepete ekleme
- ✅ **Ödeme Simülasyonu**: Basit sipariş tamamlama

## 🗄️ Veritabanı Yapısı

### Products Tablosu

| Alan        | Tip               | Açıklama                                     |
| ----------- | ----------------- | -------------------------------------------- |
| id          | INT (Primary Key) | Ürün ID'si                                   |
| name        | VARCHAR(255)      | Ürün adı                                     |
| price       | DECIMAL(10,2)     | Ürün fiyatı (TL)                             |
| image       | VARCHAR(255)      | Ürün resmi URL'i                             |
| description | TEXT              | Ürün açıklaması                              |
| specs       | JSON              | Ürün özellikleri (Mekanizma, Kasa Çapı, vb.) |

## 🔧 Geliştirme Notları

### Özelleştirme Seçenekleri

1. **Yeni Ürün Ekleme**: MySQL'e direkt INSERT komutu ile
2. **Tasarım Değişiklikleri**: `static/css/style.css` dosyasında
3. **Ek Sayfalar**: `templates/` klasöründe yeni şablon oluşturarak
4. **Veritabanı Genişletme**: Kullanıcı hesapları, sipariş geçmişi vb.

### Gelecek Geliştirmeler

- [ ] Kullanıcı kayıt/giriş sistemi
- [ ] Admin paneli (ürün yönetimi)
- [ ] Gerçek ödeme entegrasyonu
- [ ] Sipariş takip sistemi
- [ ] E-posta bildirimleri
- [ ] Ürün kategorileri ve filtreleme
- [ ] Arama özelliği

## 🐞 Sorun Giderme

### Veritabanı Bağlantı Hatası

- MySQL sunucusunun çalıştığından emin olun
- Kullanıcı adı ve şifrenizi kontrol edin
- Veritabanı adının doğru olduğunu kontrol edin

### Modül Bulunamadı Hatası

```bash
pip install flask flask-mysql-connector mysql-connector-python
```

### Port Çakışması

`app.py` dosyasının sonunda portu değiştirin:

```python
app.run(debug=True, port=5001)
```

## 📄 Lisans

Bu proje eğitim amaçlı oluşturulmuştur. Ürün görselleri Pexels'den ücretsiz kullanım lisansıyla alınmıştır.
