from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_mysql_connector import MySQL
import json

app = Flask(__name__)

# --- Yapılandırma ---
app.config['SECRET_KEY'] = 'sizin-cok-gizli-anahtariniz'  # Session için gizli anahtar
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'  # Kendi kullanıcı adınız
app.config['MYSQL_PASSWORD'] = ''  # Kendi şifreniz
app.config['MYSQL_DATABASE'] = 'saat_sitesi'
mysql = MySQL(app)

# --- Yardımcı Fonksiyonlar ---
def get_cart_details():
    """Sepetteki ürünlerin detaylarını ve toplam tutarı hesaplar."""
    cart_items = []
    total_price = 0
    total_quantity = 0
    
    # Session'da sepet yoksa boş liste ata
    if 'cart' not in session:
        session['cart'] = {}

    cart_dict = session.get('cart', {})
    if not cart_dict:
        return [], 0, 0

    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    
    # Sepetteki tüm ürün ID'lerini al
    product_ids = list(cart_dict.keys())
    if not product_ids:
        return [], 0, 0
    
    # Veritabanından tek sorgu ile tüm ürünleri çek
    query = "SELECT * FROM products WHERE id IN ({})".format(','.join(['%s'] * len(product_ids)))
    cursor.execute(query, product_ids)
    products = cursor.fetchall()
    
    products_by_id = {str(p['id']): p for p in products}

    for product_id, quantity in cart_dict.items():
        product = products_by_id.get(product_id)
        if product:
            item_total = product['price'] * quantity
            total_price += item_total
            total_quantity += quantity
            cart_items.append({
                'id': product['id'],
                'name': product['name'],
                'price': product['price'],
                'image': product['image'],
                'quantity': quantity,
                'item_total': item_total
            })

    cursor.close()
    return cart_items, total_price, total_quantity

# --- Sayfa Rotaları (Routes) ---

@app.route('/')
def index():
    """Anasayfa: Tüm ürünleri listeler."""
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    
    # Sepet bilgisini de şablona gönder
    _, _, total_quantity = get_cart_details()
    return render_template('index.html', products=products, cart_quantity=total_quantity)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Ürün Detay Sayfası"""
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()

    if product:
        # JSON string'ini Python dict'e çevir
        product['specs'] = json.loads(product['specs'])
        _, _, total_quantity = get_cart_details()
        return render_template('product_detail.html', product=product, cart_quantity=total_quantity)
    return 'Ürün bulunamadı', 404

@app.route('/cart')
def cart():
    """Sepet Sayfası"""
    cart_items, total_price, total_quantity = get_cart_details()
    return render_template('cart.html', cart_items=cart_items, total_price=total_price, cart_quantity=total_quantity)

@app.route('/checkout')
def checkout():
    """Ödeme Sayfası"""
    cart_items, total_price, total_quantity = get_cart_details()
    if not cart_items:
        return redirect(url_for('cart'))
    return render_template('checkout.html', cart_items=cart_items, total_price=total_price, cart_quantity=total_quantity)

# --- API Rotaları (Sepet İşlemleri) ---

@app.route('/api/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    """Sepete ürün ekler."""
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    product_id_str = str(product_id)

    # Ürün zaten sepetteyse miktarını 1 artır, değilse 1 olarak ekle
    cart[product_id_str] = cart.get(product_id_str, 0) + 1
    
    session.modified = True  # Session'ın güncellendiğini belirt
    _, _, total_quantity = get_cart_details()
    return jsonify({'success': True, 'message': 'Ürün sepete eklendi!', 'cart_quantity': total_quantity})

@app.route('/api/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    """Sepetteki bir ürünün miktarını günceller."""
    quantity = int(request.form.get('quantity', 0))
    product_id_str = str(product_id)
    
    if 'cart' in session and product_id_str in session['cart']:
        if quantity > 0:
            session['cart'][product_id_str] = quantity
        else: # Miktar 0 veya daha azsa ürünü sepetten çıkar
            del session['cart'][product_id_str]
        
        session.modified = True
        return redirect(url_for('cart'))
    return redirect(url_for('cart'))


@app.route('/api/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    """Ürünü sepetten kaldırır."""
    product_id_str = str(product_id)
    if 'cart' in session and product_id_str in session['cart']:
        del session['cart'][product_id_str]
        session.modified = True
    return redirect(url_for('cart'))

@app.route('/api/order/place', methods=['POST'])
def place_order():
    """Siparişi tamamlar ve sepeti temizler."""
    # Burada normalde sipariş bilgileri veritabanına kaydedilir.
    # Şimdilik sadece sepeti temizliyoruz.
    session.pop('cart', None)
    # Başarı sayfasına yönlendirme veya mesaj gösterme yapılabilir
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)