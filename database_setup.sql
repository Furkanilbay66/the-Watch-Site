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
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Ürünleri tabloya ekleyin
INSERT INTO `products` (`id`, `name`, `price`, `image`, `description`, `specs`) VALUES
(1, 'Vortex Chrono', 3499.90, 'https://images.pexels.com/photos/12997438/pexels-photo-12997438.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Dinamik ve sportif tasarım; kronograf detaylarıyla hız tutkunları için.', '{"Mekanizma": "Quartz", "Kasa Çapı": "45mm", "Su Geçirmezlik": "5 ATM"}'),
(2, 'Obsidian Knight', 2750.00, 'https://images.pexels.com/photos/13695976/pexels-photo-13695976.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Mat siyah gövde ve minimalist çizgilerle asil duruş.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "42mm", "Su Geçirmezlik": "10 ATM"}'),
(3, 'Azure Steel', 4200.50, 'https://images.pexels.com/photos/5895639/pexels-photo-5895639.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Çelik gövde ve okyanus mavisi kadranla klasik-şık denge.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "41mm", "Su Geçirmezlik": "15 ATM"}'),
(4, 'Solstice Gold', 6899.99, 'https://images.pexels.com/photos/5443566/pexels-photo-5443566.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Altın tonlarında iskelet kadran, kusursuz işçilik.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "3 ATM"}'),
(5, 'Stealth Pilot', 3950.00, 'https://images.pexels.com/photos/1432234/pexels-photo-1432234.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Havacılık esintili güçlü karakter; fonksiyonel alt kadranlar.', '{"Mekanizma": "Kronograf", "Kasa Çapı": "46mm", "Su Geçirmezlik": "10 ATM"}'),
(6, 'Terra Firma', 2100.00, 'https://images.pexels.com/photos/6343133/pexels-photo-6343133.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Sade kadran, günlük kullanım için dengeli tasarım.', '{"Mekanizma": "Quartz", "Kasa Çapı": "43mm", "Su Geçirmezlik": "5 ATM"}'),
(7, 'Nightfall', 2899.00, 'https://images.pexels.com/photos/148953/pexels-photo-148953.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Siyah kadranda maksimum okunabilirlik ve klasik çizgi.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "5 ATM"}'),
(8, 'Scarlet Pulse', 2590.00, 'https://images.pexels.com/photos/5790432/pexels-photo-5790432.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Kırmızı akrep-yelkovan vurgusuyla enerjik bir görünüm.', '{"Mekanizma": "Quartz", "Kasa Çapı": "39mm", "Su Geçirmezlik": "3 ATM"}'),
(9, 'Eclipse Dial', 3199.00, 'https://images.pexels.com/photos/1034065/pexels-photo-1034065.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Ay fazı detaylı zarif kadran, özel günler için ideal.', '{"Mekanizma": "Otomatik", "Kasa Çapı": "42mm", "Su Geçirmezlik": "5 ATM"}'),
(10, 'Ivory Mesh', 2390.00, 'https://images.pexels.com/photos/13695976/pexels-photo-13695976.jpeg?auto=compress&cs=tinysrgb&w=800', 'Mesh çelik kayış ve açık renk kadranla sade zarafet.', '{"Mekanizma": "Quartz", "Kasa Çapı": "40mm", "Su Geçirmezlik": "3 ATM"}'),
(11, 'Nebula Shadow', 3350.00, 'https://images.pexels.com/photos/16892230/pexels-photo-16892230.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Loş ışıkta derin kontrast; modern ve gizemli aura.', '{"Mekanizma": "Quartz", "Kasa Çapı": "44mm", "Su Geçirmezlik": "5 ATM"}'),
(12, 'First Light', 1990.00, 'https://images.pexels.com/photos/11097600/pexels-photo-11097600.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1', 'Büyük indeksler ve yüksek kontrastlı okunabilirlik.', '{"Mekanizma": "Quartz", "Kasa Çapı": "41mm", "Su Geçirmezlik": "3 ATM"}');