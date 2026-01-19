from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime

app = Flask(__name__)

# --- Yapılandırma ---
app.config['SECRET_KEY'] = 'demo-icin-gizli-anahtar-degistirin'

# Flask-Login kurulumu
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Bu sayfaya erişmek için giriş yapmalısınız.'
login_manager.login_message_category = 'info'

# Demo için statik veriler
DEMO_PRODUCTS = [
    {
        'id': 1,
        'name': 'Vortex Chrono',
        'price': 3499.90,
        'image': 'https://images.pexels.com/photos/12997438/pexels-photo-12997438.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Dinamik ve sportif tasarım; kronograf detaylarıyla hız tutkunları için.',
        'specs': {"Mekanizma": "Quartz", "Kasa Çapı": "45mm", "Su Geçirmezlik": "5 ATM"},
        'stock': 15,
        'category': 'Spor Saatleri'
    },
    {
        'id': 2,
        'name': 'Obsidian Knight',
        'price': 2750.00,
        'image': 'https://images.pexels.com/photos/13695976/pexels-photo-13695976.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Mat siyah gövde ve minimalist çizgilerle asil duruş.',
        'specs': {"Mekanizma": "Otomatik", "Kasa Çapı": "42mm", "Su Geçirmezlik": "10 ATM"},
        'stock': 8,
        'category': 'Klasik Saatler'
    },
    {
        'id': 3,
        'name': 'Azure Steel',
        'price': 4200.50,
        'image': 'https://images.pexels.com/photos/5895639/pexels-photo-5895639.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Çelik gövde ve okyanus mavisi kadranla klasik-şık denge.',
        'specs': {"Mekanizma": "Otomatik", "Kasa Çapı": "41mm", "Su Geçirmezlik": "15 ATM"},
        'stock': 5,
        'category': 'Lüks Saatler'
    },
    {
        'id': 4,
        'name': 'Solstice Gold',
        'price': 6899.99,
        'image': 'https://images.pexels.com/photos/5443566/pexels-photo-5443566.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Altın tonlarında iskelet kadran, kusursuz işçilik.',
        'specs': {"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "3 ATM"},
        'stock': 3,
        'category': 'Lüks Saatler'
    },
    {
        'id': 5,
        'name': 'Stealth Pilot',
        'price': 3950.00,
        'image': 'https://images.pexels.com/photos/1432234/pexels-photo-1432234.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Havacılık esintili güçlü karakter; fonksiyonel alt kadranlar.',
        'specs': {"Mekanizma": "Kronograf", "Kasa Çapı": "46mm", "Su Geçirmezlik": "10 ATM"},
        'stock': 12,
        'category': 'Spor Saatleri'
    },
    {
        'id': 6,
        'name': 'Terra Firma',
        'price': 2100.00,
        'image': 'https://images.pexels.com/photos/6343133/pexels-photo-6343133.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1',
        'description': 'Sade kadran, günlük kullanım için dengeli tasarım.',
        'specs': {"Mekanizma": "Quartz", "Kasa Çapı": "43mm", "Su Geçirmezlik": "5 ATM"},
        'stock': 20,
        'category': 'Günlük Saatler'
    }
]

DEMO_USERS = {
    'admin@asilsaat.com': {
        'id': 1,
        'email': 'admin@asilsaat.com',
        'password_hash': generate_password_hash('admin123'),
        'first_name': 'Admin',
        'last_name': 'User',
        'phone': '+90 555 123 4567',
        'address': 'Admin Adresi, İstanbul',
        'is_admin': True
    },
    'test@example.com': {
        'id': 2,
        'email': 'test@example.com',
        'password_hash': generate_password_hash('admin123'),
        'first_name': 'Test',
        'last_name': 'Kullanıcı',
        'phone': '+90 555 987 6543',
        'address': 'Test Adresi, İstanbul',
        'is_admin': False
    }
}

DEMO_ORDERS = []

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
    for user_data in DEMO_USERS.values():
        if str(user_data['id']) == str(user_id):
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

    products_by_id = {str(p['id']): p for p in DEMO_PRODUCTS}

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

    return cart_items, total_price, total_quantity

def validate_order_form(form_data):
    """Sipariş formundaki verileri doğrular."""
    errors = []
    
    required_fields = {
        'shipping_name': 'Ad Soyad',
        'shipping_address': 'Adres',
        'shipping_phone': 'Telefon'
    }
    
    for field, label in required_fields.items():
        if not form_data.get(field) or not form_data.get(field).strip():
            errors.append(f"{label} alanı zorunludur.")
    
    return errors

# --- Sayfa Rotaları (Routes) ---

@app.route('/')
def index():
    """Anasayfa: Tüm ürünleri listeler."""
    # Arama ve kategori filtreleme
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    products = DEMO_PRODUCTS.copy()
    
    if search:
        products = [p for p in products if search.lower() in p['name'].lower()]
    
    if category:
        products = [p for p in products if p['category'] == category]
    
    # Kategorileri getir
    categories = list(set(p['category'] for p in DEMO_PRODUCTS))
    categories.sort()
    
    _, _, total_quantity = get_cart_details()
    return render_template('enhanced_index.html', 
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
        if email in DEMO_USERS:
            flash('Bu e-posta adresi zaten kayıtlı.', 'error')
            return render_template('register.html')
        
        # Demo için kullanıcıyı DEMO_USERS'a ekle
        new_id = max([u['id'] for u in DEMO_USERS.values()]) + 1
        DEMO_USERS[email] = {
            'id': new_id,
            'email': email,
            'password_hash': generate_password_hash(password),
            'first_name': first_name,
            'last_name': last_name,
            'phone': phone,
            'address': address,
            'is_admin': False
        }
        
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
        
        user_data = DEMO_USERS.get(email)
        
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
    user_orders = [order for order in DEMO_ORDERS if order['user_id'] == current_user.id]
    
    _, _, total_quantity = get_cart_details()
    return render_template('profile.html', orders=user_orders, cart_quantity=total_quantity)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Ürün Detay Sayfası"""
    product = next((p for p in DEMO_PRODUCTS if p['id'] == product_id and p['stock'] > 0), None)

    if product:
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
    product = next((p for p in DEMO_PRODUCTS if p['id'] == product_id), None)
    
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
            product = next((p for p in DEMO_PRODUCTS if p['id'] == product_id), None)
            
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
    """Siparişi tamamlar."""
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
    
    # Demo için sipariş oluştur
    order_id = len(DEMO_ORDERS) + 1
    order = {
        'id': order_id,
        'user_id': current_user.id,
        'total_amount': total_price,
        'status': 'pending',
        'shipping_name': request.form.get('shipping_name'),
        'shipping_address': request.form.get('shipping_address'),
        'shipping_phone': request.form.get('shipping_phone'),
        'created_at': datetime.now(),
        'items': cart_items.copy()
    }
    
    DEMO_ORDERS.append(order)
    
    # Stokları güncelle (demo için)
    for item in cart_items:
        for product in DEMO_PRODUCTS:
            if product['id'] == item['id']:
                product['stock'] -= item['quantity']
                break
    
    # Sepeti temizle
    session.pop('cart', None)
    
    flash(f'Siparişiniz başarıyla alındı! Sipariş numaranız: #{order_id}', 'success')
    return redirect(url_for('order_success', order_id=order_id))

@app.route('/order-success/<int:order_id>')
@login_required
def order_success(order_id):
    """Sipariş başarı sayfası."""
    order = next((o for o in DEMO_ORDERS if o['id'] == order_id and o['user_id'] == current_user.id), None)
    
    if not order:
        flash('Sipariş bulunamadı.', 'error')
        return redirect(url_for('profile'))
    
    _, _, total_quantity = get_cart_details()
    return render_template('order_success.html', 
                         order=order, 
                         order_items=order['items'],
                         cart_quantity=total_quantity)

if __name__ == '__main__':
    print("🚀 Enhanced Flask Demo Sunucusu Başlatılıyor...")
    print("📍 Adres: http://127.0.0.1:5000/")
    print("👤 Kullanıcı sistemi: Aktif (Demo)")
    print("📦 Stok yönetimi: Aktif")
    print("🛒 Sipariş sistemi: Aktif")
    print("📝 Demo hesaplar:")
    print("   - admin@asilsaat.com / admin123 (Yönetici)")
    print("   - test@example.com / admin123 (Kullanıcı)")
    print("🛑 Durdurmak için Ctrl+C basın")
    app.run(debug=True, port=5001)