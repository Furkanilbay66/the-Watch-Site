-- `saat_sitesi` adında bir veritabanı oluşturun
CREATE DATABASE IF NOT EXISTS saat_sitesi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE saat_sitesi;

-- `products` tablosunu oluşturun
CREATE TABLE `products` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `image` varchar(255) NOT NULL,
  `description` text NOT NULL,
  `specs` json NOT NULL,
  `stock` int(11) NOT NULL DEFAULT 10,
  `category` varchar(100) DEFAULT 'Saat',
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- `users` tablosunu oluşturun (Kullanıcı hesapları için)
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `email` varchar(255) NOT NULL UNIQUE,
  `password_hash` varchar(255) NOT NULL,
  `first_name` varchar(100) NOT NULL,
  `last_name` varchar(100) NOT NULL,
  `phone` varchar(20),
  `address` text,
  `is_admin` boolean DEFAULT FALSE,
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- `orders` tablosunu oluşturun (Siparişler için)
CREATE TABLE `orders` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `status` enum('pending','processing','shipped','delivered','cancelled') DEFAULT 'pending',
  `shipping_name` varchar(255) NOT NULL,
  `shipping_address` text NOT NULL,
  `shipping_phone` varchar(20) NOT NULL,
  `payment_method` varchar(50) DEFAULT 'credit_card',
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- `order_items` tablosunu oluşturun (Sipariş detayları için)
CREATE TABLE `order_items` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `order_id` int(11) NOT NULL,
  `product_id` int(11) NOT NULL,
  `quantity` int(11) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Ürünleri tabloya ekleyin
INSERT INTO `products` (`id`, `name`, `price`, `image`, `description`, `specs`, `stock`, `category`) VALUES
(1, 'Vortex Chrono', 3499.90, 'https://images.pexels.com/photos/12997438/pexels-photo-12997438.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Dinamik ve sportif tasarım; kronograf detaylarıyla hız tutkunları için.', '{"Mekanizma": "Quartz", "Kasa Çapı": "45mm", "Su Geçirmezlik": "5 ATM"}', 15, 'Spor Saatleri'),
(2, 'Obsidian Knight', 2750.00, 'https://images.pexels.com/photos/13695976/pexels-photo-13695976.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Mat siyah gövde ve minimalist çizgilerle asil duruş.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "42mm", "Su Geçirmezlik": "10 ATM"}', 8, 'Klasik Saatler'),
(3, 'Azure Steel', 4200.50, 'https://images.pexels.com/photos/5895639/pexels-photo-5895639.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Çelik gövde ve okyanus mavisi kadranla klasik-şık denge.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "41mm", "Su Geçirmezlik": "15 ATM"}', 5, 'Lüks Saatler'),
(4, 'Solstice Gold', 6899.99, 'https://images.pexels.com/photos/5443566/pexels-photo-5443566.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Altın tonlarında iskelet kadran, kusursuz işçilik.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "3 ATM"}', 3, 'Lüks Saatler'),
(5, 'Stealth Pilot', 3950.00, 'https://images.pexels.com/photos/1432234/pexels-photo-1432234.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Havacılık esintili güçlü karakter; fonksiyonel alt kadranlar.', '{"Mekanizma": "Kronograf", "Kasa Çapı": "46mm", "Su Geçirmezlik": "10 ATM"}', 12, 'Spor Saatleri'),
(6, 'Terra Firma', 2100.00, 'https://images.pexels.com/photos/6343133/pexels-photo-6343133.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Sade kadran, günlük kullanım için dengeli tasarım.', '{"Mekanizma": "Quartz", "Kasa Çapı": "43mm", "Su Geçirmezlik": "5 ATM"}', 20, 'Günlük Saatler'),
(7, 'Nightfall', 2899.00, 'https://images.pexels.com/photos/148953/pexels-photo-148953.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Siyah kadranda maksimum okunabilirlik ve klasik çizgi.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "5 ATM"}', 18, 'Klasik Saatler'),
(8, 'Scarlet Pulse', 2590.00, 'https://images.pexels.com/photos/5790432/pexels-photo-5790432.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Kırmızı akrep-yelkovan vurgusuyla enerjik bir görünüm.', '{"Mekanizma": "Quartz", "Kasa Çapı": "39mm", "Su Geçirmezlik": "3 ATM"}', 25, 'Spor Saatleri'),
(9, 'Eclipse Dial', 3199.00, 'https://images.pexels.com/photos/1034065/pexels-photo-1034065.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Ay fazı detaylı zarif kadran, özel günler için ideal.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "42mm", "Su Geçirmezlik": "5 ATM"}', 7, 'Lüks Saatler'),
(10, 'Ivory Mesh', 2390.00, 'https://images.pexels.com/photos/13695976/pexels-photo-13695976.jpeg?auto=compress&cs=tinysrgb&w=800', 'Mesh çelik kayış ve açık renk kadranla sade zarafet.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "3 ATM"}', 14, 'Günlük Saatler'),
(11, 'Nebula Shadow', 3350.00, 'https://images.pexels.com/photos/16892230/pexels-photo-16892230.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Loş ışıkta derin kontrast; modern ve gizemli aura.', '{"Mekanizma": "Quartz", "Kasa Çapı": "44mm", "Su Geçirmezlik": "5 ATM"}', 9, 'Klasik Saatler'),
(12, 'First Light', 1990.00, 'https://images.pexels.com/photos/11097600/pexels-photo-11097600.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Büyük indeksler ve yüksek kontrastlı okunabilirlik.', '{"Mekanizma": "Quartz", "Kasa Çapı": "41mm", "Su Geçirmezlik": "3 ATM"}', 22, 'Günlük Saatler');

-- Demo admin kullanıcısı ekleyin (Şifre: admin123)
-- Gerçek uygulamada bu şifreyi değiştirmeyi unutmayın!
INSERT INTO `users` (`email`, `password_hash`, `first_name`, `last_name`, `phone`, `address`, `is_admin`) VALUES
('admin@asilsaat.com', 'scrypt:32768:8:1$2b01FkXeO5vlBDeQ$94b9a7e6f3c0b1b0d6f0e7e8c9d0e1f2a3b4c5d6e7f8g9h0i1j2k3l4m5n6o7p8q9r0s1t2u3v4w5x6y7z8', 'Admin', 'User', '+90 555 123 4567', 'Admin Adresi', TRUE),
('test@example.com', 'scrypt:32768:8:1$2b01FkXeO5vlBDeQ$94b9a7e6f3c0b1b0d6f0e7e8c9d0e1f2a3b4c5d6e7f8g9h0i1j2k3l4m5n6o7p8q9r0s1t2u3v4w5x6y7z8', 'Test', 'Kullanıcı', '+90 555 987 6543', 'Test Adresi, İstanbul', FALSE);