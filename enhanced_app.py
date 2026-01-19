from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_mysql_connector import MySQL
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
from datetime import datetime

app = Flask(__name__)

# --- Yapılandırma ---
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'gelistirme-icin-gizli-anahtar-degistirin')
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', '')
app.config['MYSQL_DATABASE'] = os.environ.get('MYSQL_DATABASE', 'saat_sitesi')

# Flask-Login kurulumu
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Bu sayfaya erişmek için giriş yapmalısınız.'
login_manager.login_message_category = 'info'

mysql = MySQL(app)

# --- User Model ---
class User(UserMixin):
    def __init__(self, id, email, first_name, last_name, phone=None, address=None, is_admin=False):
        self.id = id
        self.email = email
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.address = address
        self.is_admin = is_admin
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

@login_manager.user_loader
def load_user(user_id):
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    cursor.close()
    
    if user_data:
        return User(
            id=user_data['id'],
            email=user_data['email'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            phone=user_data['phone'],
            address=user_data['address'],
            is_admin=user_data['is_admin']
        )
    return None

# --- Yardımcı Fonksiyonlar ---
def get_cart_details():
    """Sepetteki ürünlerin detaylarını ve toplam tutarı hesaplar."""
    cart_items = []
    total_price = 0
    total_quantity = 0
    
    if 'cart' not in session:
        session['cart'] = {}

    cart_dict = session.get('cart', {})
    if not cart_dict:
        return [], 0, 0

    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    
    product_ids = list(cart_dict.keys())
    if not product_ids:
        return [], 0, 0
    
    query = "SELECT * FROM products WHERE id IN ({})".format(','.join(['%s'] * len(product_ids)))
    cursor.execute(query, product_ids)
    products = cursor.fetchall()
    
    products_by_id = {str(p['id']): p for p in products}

    for product_id, quantity in cart_dict.items():
        product = products_by_id.get(product_id)
        if product:
            # Stok kontrolü
            available_stock = product['stock']
            if quantity > available_stock:
                quantity = available_stock
                session['cart'][product_id] = quantity
                session.modified = True
            
            item_total = product['price'] * quantity
            total_price += item_total
            total_quantity += quantity
            cart_items.append({
                'id': product['id'],
                'name': product['name'],
                'price': product['price'],
                'image': product['image'],
                'quantity': quantity,
                'item_total': item_total,
                'stock': available_stock
            })

    cursor.close()
    return cart_items, total_price, total_quantity

def validate_order_form(form_data):
    """Sipariş formundaki verileri doğrular."""
    errors = []
    
    required_fields = {
        'shipping_name': 'Ad Soyad',
        'shipping_address': 'Adres',
        'shipping_phone': 'Telefon',
        'card_name': 'Kart Üzerindeki İsim',
        'card_number': 'Kart Numarası',
        'card_expiry': 'Son Kullanım Tarihi',
        'card_cvc': 'CVC'
    }
    
    for field, label in required_fields.items():
        if not form_data.get(field) or not form_data.get(field).strip():
            errors.append(f"{label} alanı zorunludur.")
    
    # Telefon numarası basit kontrolü
    phone = form_data.get('shipping_phone', '').strip()
    if phone and len(phone) < 10:
        errors.append("Geçerli bir telefon numarası giriniz.")
    
    # Kart numarası basit kontrolü
    card_number = form_data.get('card_number', '').replace(' ', '').replace('-', '')
    if card_number and (len(card_number) < 13 or len(card_number) > 19):
        errors.append("Geçerli bir kart numarası giriniz.")
    
    return errors

# --- Sayfa Rotaları (Routes) ---

@app.route('/')
def index():
    """Anasayfa: Tüm ürünleri listeler."""
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    
    # Arama ve kategori filtreleme
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = "SELECT * FROM products WHERE stock > 0"
    params = []
    
    if search:
        query += " AND name LIKE %s"
        params.append(f"%{search}%")
    
    if category:
        query += " AND category = %s"
        params.append(category)
    
    query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    products = cursor.fetchall()
    
    # Kategorileri getir
    cursor.execute("SELECT DISTINCT category FROM products WHERE stock > 0 ORDER BY category")
    categories = [row['category'] for row in cursor.fetchall()]
    
    cursor.close()
    
    _, _, total_quantity = get_cart_details()
    return render_template('index.html', 
                         products=products, 
                         categories=categories,
                         current_search=search,
                         current_category=category,
                         cart_quantity=total_quantity)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Kullanıcı kayıt sayfası."""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        
        # Doğrulama
        if not all([email, password, first_name, last_name]):
            flash('Tüm gerekli alanları doldurunuz.', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Şifreler eşleşmiyor.', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Şifre en az 6 karakter olmalıdır.', 'error')
            return render_template('register.html')
        
        # E-posta kontrolü
        conn = mysql.connection
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            cursor.close()
            flash('Bu e-posta adresi zaten kayıtlı.', 'error')
            return render_template('register.html')
        
        # Kullanıcıyı kaydet
        password_hash = generate_password_hash(password)
        cursor.execute("""
            INSERT INTO users (email, password_hash, first_name, last_name, phone, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (email, password_hash, first_name, last_name, phone, address))
        conn.commit()
        cursor.close()
        
        flash('Hesabınız başarıyla oluşturuldu! Şimdi giriş yapabilirsiniz.', 'success')
        return redirect(url_for('login'))
    
    _, _, total_quantity = get_cart_details()
    return render_template('register.html', cart_quantity=total_quantity)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Kullanıcı giriş sayfası."""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('E-posta ve şifre giriniz.', 'error')
            return render_template('login.html')
        
        conn = mysql.connection
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user_data = cursor.fetchone()
        cursor.close()
        
        if user_data and check_password_hash(user_data['password_hash'], password):
            user = User(
                id=user_data['id'],
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                phone=user_data['phone'],
                address=user_data['address'],
                is_admin=user_data['is_admin']
            )
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Hoş geldiniz, {user.first_name}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Geçersiz e-posta veya şifre.', 'error')
    
    _, _, total_quantity = get_cart_details()
    return render_template('login.html', cart_quantity=total_quantity)

@app.route('/logout')
@login_required
def logout():
    """Kullanıcı çıkış."""
    logout_user()
    flash('Başarıyla çıkış yaptınız.', 'info')
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    """Kullanıcı profil sayfası."""
    # Kullanıcının siparişlerini getir
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.*, COUNT(oi.id) as item_count 
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE o.user_id = %s
        GROUP BY o.id
        ORDER BY o.created_at DESC
    """, (current_user.id,))
    orders = cursor.fetchall()
    cursor.close()
    
    _, _, total_quantity = get_cart_details()
    return render_template('profile.html', orders=orders, cart_quantity=total_quantity)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Ürün Detay Sayfası"""
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE id = %s AND stock > 0", (product_id,))
    product = cursor.fetchone()
    cursor.close()

    if product:
        product['specs'] = json.loads(product['specs'])
        _, _, total_quantity = get_cart_details()
        return render_template('product_detail.html', product=product, cart_quantity=total_quantity)
    return 'Ürün bulunamadı veya stokta yok', 404

@app.route('/cart')
def cart():
    """Sepet Sayfası"""
    cart_items, total_price, total_quantity = get_cart_details()
    return render_template('cart.html', cart_items=cart_items, total_price=total_price, cart_quantity=total_quantity)

@app.route('/checkout')
@login_required
def checkout():
    """Ödeme Sayfası"""
    cart_items, total_price, total_quantity = get_cart_details()
    if not cart_items:
        flash('Sepetiniz boş. Önce ürün ekleyiniz.', 'warning')
        return redirect(url_for('cart'))
    return render_template('checkout.html', cart_items=cart_items, total_price=total_price, cart_quantity=total_quantity)

# --- API Rotaları (Sepet İşlemleri) ---

@app.route('/api/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    """Sepete ürün ekler."""
    # Stok kontrolü
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT stock FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    
    if not product or product['stock'] <= 0:
        return jsonify({'success': False, 'message': 'Ürün stokta yok!'})
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    product_id_str = str(product_id)
    current_quantity = cart.get(product_id_str, 0)
    
    if current_quantity >= product['stock']:
        return jsonify({'success': False, 'message': 'Stok yetersiz!'})
    
    cart[product_id_str] = current_quantity + 1
    session.modified = True
    
    _, _, total_quantity = get_cart_details()
    return jsonify({'success': True, 'message': 'Ürün sepete eklendi!', 'cart_quantity': total_quantity})

@app.route('/api/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    """Sepetteki bir ürünün miktarını günceller."""
    quantity = int(request.form.get('quantity', 0))
    product_id_str = str(product_id)
    
    if 'cart' in session and product_id_str in session['cart']:
        if quantity > 0:
            # Stok kontrolü
            conn = mysql.connection
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT stock FROM products WHERE id = %s", (product_id,))
            product = cursor.fetchone()
            cursor.close()
            
            if product and quantity <= product['stock']:
                session['cart'][product_id_str] = quantity
            else:
                flash('Stok yetersiz!', 'error')
        else:
            del session['cart'][product_id_str]
        
        session.modified = True
    
    return redirect(url_for('cart'))

@app.route('/api/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    """Ürünü sepetten kaldırır."""
    product_id_str = str(product_id)
    if 'cart' in session and product_id_str in session['cart']:
        del session['cart'][product_id_str]
        session.modified = True
        flash('Ürün sepetten kaldırıldı.', 'info')
    return redirect(url_for('cart'))

@app.route('/api/order/place', methods=['POST'])
@login_required
def place_order():
    """Siparişi tamamlar ve veritabanına kaydeder."""
    # Form doğrulaması
    errors = validate_order_form(request.form)
    if errors:
        for error in errors:
            flash(error, 'error')
        return redirect(url_for('checkout'))
    
    # Sepet kontrolü
    cart_items, total_price, total_quantity = get_cart_details()
    if not cart_items:
        flash('Sepetiniz boş!', 'error')
        return redirect(url_for('cart'))
    
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Sipariş kaydı oluştur
        cursor.execute("""
            INSERT INTO orders (user_id, total_amount, shipping_name, shipping_address, shipping_phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            current_user.id,
            total_price,
            request.form.get('shipping_name'),
            request.form.get('shipping_address'),
            request.form.get('shipping_phone')
        ))
        
        order_id = cursor.lastrowid
        
        # Sipariş detaylarını kaydet ve stokları güncelle
        for item in cart_items:
            cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
            """, (order_id, item['id'], item['quantity'], item['price']))
            
            # Stok güncelle
            cursor.execute("""
                UPDATE products SET stock = stock - %s WHERE id = %s
            """, (item['quantity'], item['id']))
        
        conn.commit()
        
        # Sepeti temizle
        session.pop('cart', None)
        
        flash(f'Siparişiniz başarıyla alındı! Sipariş numaranız: #{order_id}', 'success')
        return redirect(url_for('order_success', order_id=order_id))
        
    except Exception as e:
        conn.rollback()
        flash('Sipariş işlenirken bir hata oluştu. Lütfen tekrar deneyiniz.', 'error')
        return redirect(url_for('checkout'))
    finally:
        cursor.close()

@app.route('/order-success/<int:order_id>')
@login_required
def order_success(order_id):
    """Sipariş başarı sayfası."""
    # Siparişin kullanıcıya ait olduğunu kontrol et
    conn = mysql.connection
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.*, oi.quantity, oi.price, p.name as product_name
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        WHERE o.id = %s AND o.user_id = %s
    """, (order_id, current_user.id))
    
    order_data = cursor.fetchall()
    cursor.close()
    
    if not order_data:
        flash('Sipariş bulunamadı.', 'error')
        return redirect(url_for('profile'))
    
    order_info = order_data[0]
    order_items = order_data
    
    _, _, total_quantity = get_cart_details()
    return render_template('order_success.html', 
                         order=order_info, 
                         order_items=order_items,
                         cart_quantity=total_quantity)

if __name__ == '__main__':
    print("🚀 Flask E-Ticaret Sunucusu Başlatılıyor...")
    print("📍 Adres: http://127.0.0.1:5000/")
    print("👤 Kullanıcı sistemi: Aktif")
    print("📦 Stok yönetimi: Aktif")
    print("🛒 Sipariş sistemi: Aktif")
    print("🛑 Durdurmak için Ctrl+C basın")
    app.run(debug=True)