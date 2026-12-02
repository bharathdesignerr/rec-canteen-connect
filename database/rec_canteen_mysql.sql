-- MySQL dump 10.13  Distrib 8.4.9, for Win64 (x86_64)
--
-- Host: localhost    Database: rec_canteen_db
-- ------------------------------------------------------
-- Server version	8.4.9

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `rec_canteen_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `rec_canteen_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `rec_canteen_db`;

--
-- Table structure for table `audit_logs`
--

DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `audit_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_email` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `action` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `entity_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `entity_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `details` text COLLATE utf8mb4_unicode_ci,
  `ip_address` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=48 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `audit_logs`
--

LOCK TABLES `audit_logs` WRITE;
/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
INSERT INTO `audit_logs` VALUES (1,'test.student@rajalakshmi.edu.in','STUDENT_REGISTER','USER','4','Registered student test.student@rajalakshmi.edu.in','127.0.0.1','2026-10-25 14:33:55'),(2,'test.student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','4','User test.student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:33:55'),(3,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:33:55'),(4,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:33:55'),(5,'student@rajalakshmi.edu.in','ORDER_PLACED','ORDER','1','Order REC-ORD-20261025-0001 created with token REC-BB-001 (Amount: INR 195.00)','127.0.0.1','2026-10-25 14:33:55'),(6,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:33:56'),(7,'student@rajalakshmi.edu.in','UNAUTHORIZED_ADMIN_ACCESS_ATTEMPT','SECURITY','3','Email student@rajalakshmi.edu.in attempted to access privileged route /api/admin/dashboard','127.0.0.1','2026-10-25 14:33:56'),(8,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:56'),(9,'abdulrahim.u.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','2','User abdulrahim.u.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:56'),(10,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:56'),(11,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','1','Order REC-ORD-20261025-0001 status updated to Ready for Pickup','127.0.0.1','2026-10-25 14:33:56'),(12,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_PAYMENT_UPDATE','ORDER','1','Payment marked as Paid for REC-ORD-20261025-0001','127.0.0.1','2026-10-25 14:33:56'),(13,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','1','Order REC-ORD-20261025-0001 status updated to Completed','127.0.0.1','2026-10-25 14:33:56'),(14,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:56'),(15,'bharath.s.2025.csd@rajalakshmi.edu.in','RESTOCK_PRODUCT','PRODUCT','1','Restocked Classic Mint Mojito by +25 units (Total: 57)','127.0.0.1','2026-10-25 14:33:56'),(16,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_ORDER_PLACED','ORDER','2','Faculty Demo Order REC-DEMO-20261025-0002 created with token REC-DEMO-002','127.0.0.1','2026-10-25 14:33:56'),(17,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:56'),(18,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_RESET','SYSTEM',NULL,'Demo presentation data reset. Removed 1 demo records.','127.0.0.1','2026-10-25 14:33:56'),(19,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:33:57'),(20,'bharath.s.2025.csd@rajalakshmi.edu.in','PRODUCT_CREATED','PRODUCT','122','Created new product Special Podi Idli (2 Pcs) for canteen #1','127.0.0.1','2026-10-25 14:33:57'),(21,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_ORDER_PLACED','ORDER','3','Faculty Demo Order REC-DEMO-20261025-0002 created with token REC-DEMO-002','127.0.0.1','2026-10-25 14:33:57'),(22,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','3','Order REC-DEMO-20261025-0002 status updated to Ready for Pickup','127.0.0.1','2026-10-25 14:33:57'),(23,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','3','Order REC-DEMO-20261025-0002 status updated to Collected','127.0.0.1','2026-10-25 14:33:57'),(24,'bharath.s.2025.csd@rajalakshmi.edu.in','PRODUCT_DELETED','PRODUCT','122','Deleted product Special Podi Idli (2 Pcs) from canteen #1','127.0.0.1','2026-10-25 14:33:57'),(25,'test.student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','4','User test.student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:34:33'),(26,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:34:33'),(27,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:34:33'),(28,'student@rajalakshmi.edu.in','ORDER_PLACED','ORDER','4','Order REC-ORD-20261025-0004 created with token REC-BB-004 (Amount: INR 195.00)','127.0.0.1','2026-10-25 14:34:33'),(29,'student@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','3','User student@rajalakshmi.edu.in logged in (admin_portal=False)','127.0.0.1','2026-10-25 14:34:34'),(30,'student@rajalakshmi.edu.in','UNAUTHORIZED_ADMIN_ACCESS_ATTEMPT','SECURITY','3','Email student@rajalakshmi.edu.in attempted to access privileged route /api/admin/dashboard','127.0.0.1','2026-10-25 14:34:34'),(31,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:34'),(32,'abdulrahim.u.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','2','User abdulrahim.u.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:34'),(33,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:34'),(34,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','1','Order REC-ORD-20261025-0001 status updated to Ready for Pickup','127.0.0.1','2026-10-25 14:34:34'),(35,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_PAYMENT_UPDATE','ORDER','1','Payment marked as Paid for REC-ORD-20261025-0001','127.0.0.1','2026-10-25 14:34:34'),(36,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','1','Order REC-ORD-20261025-0001 status updated to Completed','127.0.0.1','2026-10-25 14:34:34'),(37,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:34'),(38,'bharath.s.2025.csd@rajalakshmi.edu.in','RESTOCK_PRODUCT','PRODUCT','1','Restocked Classic Mint Mojito by +25 units (Total: 79)','127.0.0.1','2026-10-25 14:34:34'),(39,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_ORDER_PLACED','ORDER','5','Faculty Demo Order REC-DEMO-20261025-0005 created with token REC-DEMO-005','127.0.0.1','2026-10-25 14:34:34'),(40,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:34'),(41,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_RESET','SYSTEM',NULL,'Demo presentation data reset. Removed 2 demo records.','127.0.0.1','2026-10-25 14:34:35'),(42,'bharath.s.2025.csd@rajalakshmi.edu.in','LOGIN_SUCCESS','USER','1','User bharath.s.2025.csd@rajalakshmi.edu.in logged in (admin_portal=True)','127.0.0.1','2026-10-25 14:34:35'),(43,'bharath.s.2025.csd@rajalakshmi.edu.in','PRODUCT_CREATED','PRODUCT','123','Created new product Special Podi Idli (2 Pcs) for canteen #1','127.0.0.1','2026-10-25 14:34:35'),(44,'bharath.s.2025.csd@rajalakshmi.edu.in','DEMO_ORDER_PLACED','ORDER','6','Faculty Demo Order REC-DEMO-20261025-0005 created with token REC-DEMO-005','127.0.0.1','2026-10-25 14:34:35'),(45,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','6','Order REC-DEMO-20261025-0005 status updated to Ready for Pickup','127.0.0.1','2026-10-25 14:34:35'),(46,'bharath.s.2025.csd@rajalakshmi.edu.in','ORDER_STATUS_UPDATE','ORDER','6','Order REC-DEMO-20261025-0005 status updated to Collected','127.0.0.1','2026-10-25 14:34:35'),(47,'bharath.s.2025.csd@rajalakshmi.edu.in','PRODUCT_DELETED','PRODUCT','123','Deleted product Special Podi Idli (2 Pcs) from canteen #1','127.0.0.1','2026-10-25 14:34:35');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `canteens`
--

DROP TABLE IF EXISTS `canteens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `canteens` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `slug` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `code` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `tagline` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `location` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `opening_time` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `closing_time` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `image_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `canteens`
--

LOCK TABLES `canteens` WRITE;
/*!40000 ALTER TABLE `canteens` DISABLE KEYS */;
INSERT INTO `canteens` VALUES (1,'Black Bug','black-bug','BB','Snacks, Sandwiches & Coolers Hub','Named after REC mascot Aadhi! Signature mojitos, loaded fries, sandwiches, and student quick bites.','Near Purple Square / Sports Complex','08:30 AM','07:30 PM',1,'/images/canteens/black-bug.jpg','2026-10-25 14:33:43'),(2,'Cafe Seva (Shop 1)','cafe-seva','CS','Authentic Tiffin, Biryani & Bakery','The classic campus hub for crispy dosas, steaming idlis, egg puffs, fragrant veg biryani, and quick snacks.','Main Academic Block Ground Floor','08:00 AM','07:00 PM',1,'/images/canteens/cafe-seva.jpg','2026-10-25 14:33:43'),(3,'Domino\'s Veg Express','dominos-veg','DOM','Fresh Baked Veg Pizzas & Garlic Bread','Official campus pizza corner featuring golden corn pizzas, stuffed garlic breads, tacos, and choco lava cakes.','Food Court Phase 1, Counter 3','10:00 AM','08:00 PM',1,'/images/canteens/dominos.jpg','2026-10-25 14:33:43'),(4,'Fresh Juice Corner','fresh-juice','FJ','100% Pure Fruit Juices & Sugarcane','Refreshing freshly squeezed mosambi, pomegranate, ABC detox juices, fresh sugarcane juice, and cold nannari.','Central Quadrangle Gazebo','08:00 AM','06:30 PM',1,'/images/canteens/fresh-juice.jpg','2026-10-25 14:33:43'),(5,'Hotspot','hotspot','HS','Maggi, Filter Coffee & Quick Chai','The go-to student hotspot for hot classic cheese Maggi, authentic South Indian filter coffee, and tea breaks.','Library Avenue Walkway','08:00 AM','07:30 PM',1,'/images/canteens/hotspot.jpg','2026-10-25 14:33:43'),(6,'Southern Spice Mess','southern-spice','SS','Traditional South Indian Thali & Tiffin','Wholesome full meals, ghee roast dosas, medu vadas, and authentic curd rice for heavy lunchtime cravings.','Main Dining Block Level 1','07:30 AM','04:00 PM',1,'/images/canteens/southern-spice.jpg','2026-10-25 14:33:43'),(7,'Campus Chaat Corner','campus-chaat','CC','Crispy Pani Puri, Bhel & Pav Bhaji','Tangy and spicy Mumbai & Delhi street chaats made fresh with mineral water and hygiene guarantee.','Near Mechanical Engineering Block','11:00 AM','07:00 PM',1,'/images/canteens/chaat.jpg','2026-10-25 14:33:43'),(8,'Brew & Bakes Kiosk','brew-and-bakes','BBK','Artisan Coffee, Muffins & Shakes','Specialty espresso brews, frothy cappuccinos, blueberry muffins, and rich chocolate thick shakes.','IT & Biotech Block Lobby','08:30 AM','06:00 PM',1,'/images/canteens/brew-bakes.jpg','2026-10-25 14:33:43'),(9,'Hut Cafe (Shop 2)','hut-cafe','HC','Ice Cream Cones, Swirls & Tiffin','Soft serve ice cream, cones, cups, meals, and evening snacks.','Central Amenities Block Ground Floor','08:00 AM','08:00 PM',1,'/images/canteens/hut-cafe.jpg','2026-10-25 14:33:43'),(10,'RSC Mart','rsc-mart','RSC','Campus Mart • Juices, Snacks & Stationery','Official campus store for notebooks, geometry boxes, Cavin\'s, Keventers, chips & daily essentials.','Student Activity Centre Lobby','08:00 AM','08:30 PM',1,'/images/canteens/rsc-mart.jpg','2026-10-25 14:33:43'),(11,'Wok On','wok-on','WO','Wok Tossed Fried Rice & Manchurian','Indo-Chinese specialties: egg fried rice, paneer noodles, and spicy gobi manchurian.','Food Court Phase 1, Counter 2','11:00 AM','07:30 PM',1,'/images/canteens/wok-on.jpg','2026-10-25 14:33:43'),(12,'Yippee Corner','yippee','YIP','Signature Yippee Noodles & Sandwiches','Hot sizzling Yippee noodles, peri-peri noodles, egg sandwiches, and quick break snacks.','Food Court Phase 2, Counter 4','08:30 AM','07:30 PM',1,'/images/canteens/yippee.jpg','2026-10-25 14:33:43');
/*!40000 ALTER TABLE `canteens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cart_items`
--

DROP TABLE IF EXISTS `cart_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cart_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `cart_id` int NOT NULL,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_cart_product` (`cart_id`,`product_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `cart_items_ibfk_1` FOREIGN KEY (`cart_id`) REFERENCES `carts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `cart_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cart_items`
--

LOCK TABLES `cart_items` WRITE;
/*!40000 ALTER TABLE `cart_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `cart_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `carts`
--

DROP TABLE IF EXISTS `carts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `carts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `canteen_id` int DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `canteen_id` (`canteen_id`),
  CONSTRAINT `carts_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `carts_ibfk_2` FOREIGN KEY (`canteen_id`) REFERENCES `canteens` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `carts`
--

LOCK TABLES `carts` WRITE;
/*!40000 ALTER TABLE `carts` DISABLE KEYS */;
INSERT INTO `carts` VALUES (1,3,NULL,'2026-10-25 14:33:55','2026-10-25 14:34:33');
/*!40000 ALTER TABLE `carts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `slug` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `icon` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (1,'Mojitos & Coolers','mojitos-coolers','🍹'),(2,'Cold Drinks & Beverages','cold-drinks-beverages','🥤'),(3,'Sandwiches','sandwiches','🥪'),(4,'Fries & Potato Sides','fries-sides','🍟'),(5,'Burgers & Wraps','burgers-wraps','🍔'),(6,'Quick Bites & Snacks','quick-bites-snacks','🥟'),(7,'Morning Tiffin','morning-tiffin','🥞'),(8,'Main Course & Meals','main-course-meals','🍛'),(9,'Noodles & Parotta','noodles-parotta','🍜'),(10,'Bakery Items','bakery-items','🥐'),(11,'Pizzas & Garlic Breads','pizzas-garlic-breads','🍕'),(12,'Desserts & Sweets','desserts-sweets','🍰'),(13,'Fresh Fruit Juices','fresh-fruit-juices','🧃'),(14,'Sugarcane & Specials','sugarcane-specials','🎋'),(15,'Maggi & Hot Beverages','maggi-hot-beverages','☕'),(16,'Chaat & Street Delights','chaat-street-delights','🍲'),(17,'Healthy Fitness Bowls','healthy-fitness-bowls','🥗'),(18,'Wok Fried Rice & Manchurian','chinese-wok','🥡'),(19,'Ice Creams & Soft Swirls','ice-cream-cones','🍦'),(20,'Campus Mart & Stationery','stationery-mart','✏️'),(21,'Yippee Noodles Special','yippee-noodles','🍜');
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory`
--

DROP TABLE IF EXISTS `inventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL,
  `low_stock_threshold` int NOT NULL,
  `is_sold_out` tinyint(1) DEFAULT NULL,
  `last_restocked_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_inventory_product_id` (`product_id`),
  CONSTRAINT `inventory_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=124 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory`
--

LOCK TABLES `inventory` WRITE;
/*!40000 ALTER TABLE `inventory` DISABLE KEYS */;
INSERT INTO `inventory` VALUES (1,1,79,10,0,'2026-10-25 14:34:34','2026-10-25 14:34:34'),(2,2,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(3,3,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(4,4,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(5,5,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(6,6,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(7,7,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(8,8,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(9,9,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(10,10,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(11,11,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(12,12,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(13,13,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(14,14,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(15,15,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(16,16,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(17,17,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(18,18,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(19,19,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(20,20,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(21,21,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(22,22,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(23,23,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(24,24,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(25,25,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(26,26,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(27,27,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(28,28,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(29,29,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(30,30,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(31,31,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(32,32,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(33,33,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(34,34,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(35,35,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(36,36,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(37,37,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(38,38,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(39,39,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(40,40,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(41,41,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(42,42,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(43,43,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(44,44,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(45,45,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(46,46,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(47,47,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(48,48,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(49,49,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(50,50,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(51,51,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(52,52,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(53,53,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(54,54,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(55,55,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(56,56,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(57,57,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(58,58,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(59,59,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(60,60,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(61,61,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(62,62,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(63,63,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(64,64,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(65,65,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(66,66,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(67,67,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(68,68,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(69,69,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(70,70,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(71,71,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(72,72,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(73,73,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(74,74,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(75,75,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(76,76,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(77,77,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(78,78,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(79,79,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(80,80,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(81,81,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(82,82,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(83,83,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(84,84,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(85,85,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(86,86,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(87,87,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(88,88,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(89,89,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(90,90,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(91,91,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(92,92,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(93,93,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(94,94,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(95,95,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(96,96,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(97,97,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(98,98,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(99,99,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(100,100,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(101,101,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(102,102,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(103,103,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(104,104,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(105,105,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(106,106,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(107,107,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(108,108,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(109,109,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(110,110,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(111,111,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(112,112,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(113,113,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(114,114,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(115,115,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(116,116,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(117,117,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(118,118,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(119,119,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(120,120,5,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43'),(121,121,35,10,0,'2026-10-25 14:33:43','2026-10-25 14:33:43');
/*!40000 ALTER TABLE `inventory` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory_transactions`
--

DROP TABLE IF EXISTS `inventory_transactions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_transactions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `product_id` int NOT NULL,
  `change_amount` int NOT NULL,
  `reason` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `reference_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_by` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `inventory_transactions_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory_transactions`
--

LOCK TABLES `inventory_transactions` WRITE;
/*!40000 ALTER TABLE `inventory_transactions` DISABLE KEYS */;
INSERT INTO `inventory_transactions` VALUES (1,1,-3,'ORDER_RESERVATION','REC-ORD-20261025-0001','system','2026-10-25 14:33:55'),(2,1,25,'ADMIN_RESTOCK','ADMIN:bharath.s.2025.csd@rajalakshmi.edu.in','bharath.s.2025.csd@rajalakshmi.edu.in','2026-10-25 14:33:56'),(3,1,-3,'ORDER_RESERVATION','REC-ORD-20261025-0004','system','2026-10-25 14:34:33'),(4,1,25,'ADMIN_RESTOCK','ADMIN:bharath.s.2025.csd@rajalakshmi.edu.in','bharath.s.2025.csd@rajalakshmi.edu.in','2026-10-25 14:34:34');
/*!40000 ALTER TABLE `inventory_transactions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int DEFAULT NULL,
  `product_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `unit_price` decimal(10,2) NOT NULL,
  `quantity` int NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `product_id` (`product_id`),
  KEY `ix_order_items_order_id` (`order_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,1,'Classic Mint Mojito',65.00,3,195.00),(4,4,1,'Classic Mint Mojito',65.00,3,195.00),(6,6,NULL,'Special Podi Idli (2 Pcs)',50.00,1,50.00);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_status_history`
--

DROP TABLE IF EXISTS `order_status_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_status_history` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `status` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `changed_by` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `comment` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  CONSTRAINT `order_status_history_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_status_history`
--

LOCK TABLES `order_status_history` WRITE;
/*!40000 ALTER TABLE `order_status_history` DISABLE KEYS */;
INSERT INTO `order_status_history` VALUES (1,1,'Placed','student@rajalakshmi.edu.in','Order pre-order placed successfully.','2026-10-25 14:33:55'),(2,1,'Ready for Pickup','bharath.s.2025.csd@rajalakshmi.edu.in','Counter staff called token for student pickup','2026-10-25 14:33:56'),(3,1,'Completed','bharath.s.2025.csd@rajalakshmi.edu.in','Status changed from Ready for Pickup to Completed by admin','2026-10-25 14:33:56'),(12,4,'Placed','student@rajalakshmi.edu.in','Order pre-order placed successfully.','2026-10-25 14:34:33'),(13,1,'Ready for Pickup','bharath.s.2025.csd@rajalakshmi.edu.in','Counter staff called token for student pickup','2026-10-25 14:34:34'),(14,1,'Completed','bharath.s.2025.csd@rajalakshmi.edu.in','Status changed from Ready for Pickup to Completed by admin','2026-10-25 14:34:34'),(20,6,'Placed','bharath.s.2025.csd@rajalakshmi.edu.in','Order pre-order placed successfully.','2026-10-25 14:34:35'),(21,6,'Ready for Pickup','bharath.s.2025.csd@rajalakshmi.edu.in','Status changed from Placed to Ready for Pickup by admin','2026-10-25 14:34:35'),(22,6,'Collected','bharath.s.2025.csd@rajalakshmi.edu.in','Status changed from Ready for Pickup to Collected by admin','2026-10-25 14:34:35');
/*!40000 ALTER TABLE `order_status_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_number` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `user_id` int NOT NULL,
  `canteen_id` int NOT NULL,
  `subtotal` decimal(10,2) NOT NULL,
  `tax_fee` decimal(10,2) DEFAULT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `payment_status` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `order_status` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `payment_method` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `pickup_notes` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `estimated_prep_minutes` int DEFAULT NULL,
  `is_demo` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_orders_order_number` (`order_number`),
  KEY `ix_orders_order_status` (`order_status`),
  KEY `ix_orders_payment_status` (`payment_status`),
  KEY `ix_orders_user_id` (`user_id`),
  KEY `ix_orders_created_at` (`created_at`),
  KEY `ix_orders_is_demo` (`is_demo`),
  KEY `ix_orders_canteen_id` (`canteen_id`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `orders_ibfk_2` FOREIGN KEY (`canteen_id`) REFERENCES `canteens` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'REC-ORD-20261025-0001',3,1,195.00,0.00,195.00,'Paid','Completed','PAY_AT_PICKUP','Test automated order with less ice',10,0,'2026-10-25 14:33:55','2026-10-25 14:34:34'),(4,'REC-ORD-20261025-0004',3,1,195.00,0.00,195.00,'Pending','Placed','PAY_AT_PICKUP','Test automated order with less ice',10,0,'2026-10-25 14:34:33','2026-10-25 14:34:33'),(6,'REC-DEMO-20261025-0005',1,1,50.00,0.00,50.00,'Demo Paid (Faculty Evaluation)','Collected','UPI_DEMO','Live Faculty Presentation Demo Order',10,1,'2026-10-25 14:34:35','2026-10-25 14:34:35');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `payment_reference` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `payment_method` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `gateway_response` text COLLATE utf8mb4_unicode_ci,
  `verified_at` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `payment_reference` (`payment_reference`),
  KEY `order_id` (`order_id`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (1,1,'PAY-REC-ORD-20261025-0001-PAY_AT_PICKUP',195.00,'PAY_AT_PICKUP','Paid',NULL,'2026-10-25 14:34:34','2026-10-25 14:33:55'),(4,4,'PAY-REC-ORD-20261025-0004-PAY_AT_PICKUP',195.00,'PAY_AT_PICKUP','Pending',NULL,NULL,'2026-10-25 14:34:33'),(6,6,'PAY-REC-DEMO-20261025-0005-UPI_DEMO',50.00,'UPI_DEMO','Demo Paid (Faculty Evaluation)','DEMO_GATEWAY: Method UPI_DEMO approved for faculty evaluation.','2026-10-25 14:34:35','2026-10-25 14:34:35');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `canteen_id` int NOT NULL,
  `category_id` int DEFAULT NULL,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `price` decimal(10,2) NOT NULL,
  `discount_price` decimal(10,2) DEFAULT NULL,
  `is_veg` tinyint(1) DEFAULT NULL,
  `image_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `prep_time_minutes` int DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_products_category_id` (`category_id`),
  KEY `ix_products_canteen_id` (`canteen_id`),
  KEY `ix_products_is_active` (`is_active`),
  CONSTRAINT `products_ibfk_1` FOREIGN KEY (`canteen_id`) REFERENCES `canteens` (`id`) ON DELETE CASCADE,
  CONSTRAINT `products_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=124 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,1,1,'Classic Mint Mojito','Crisp garden fresh mint muddled with sparkling soda and lime',70.00,65.00,1,'/images/food/mint-mojito.jpg',5,1,'2026-10-25 14:33:43'),(2,1,1,'Blue Lagoon Mojito','Vibrant citrus blue cooler with refreshing mint and crushed ice',80.00,75.00,1,'/images/food/blue-lagoon.jpg',5,1,'2026-10-25 14:33:43'),(3,1,1,'Green Apple Mojito','Tart crisp green apple blend with fizzy soda and mint',80.00,NULL,1,'/images/food/green-apple.jpg',5,1,'2026-10-25 14:33:43'),(4,1,1,'Watermelon Mojito','Fresh sweet watermelon chunks crushed with cooling mint',75.00,70.00,1,'/images/food/watermelon-mojito.jpg',5,1,'2026-10-25 14:33:43'),(5,1,1,'Strawberry Mojito','Sweet berry infused refreshing cooler with fizzy soda',80.00,NULL,1,'/images/food/strawberry-mojito.jpg',5,1,'2026-10-25 14:33:43'),(6,1,1,'Passion Fruit Mojito','Tropical passion fruit twist with zesty lime and bubbles',80.00,75.00,1,'/images/food/passion-fruit.jpg',5,1,'2026-10-25 14:33:43'),(7,1,1,'Classic Lemon Soda','Fizzy sweet and salted lemon refresher',40.00,NULL,1,'/images/food/lemon-soda.jpg',3,1,'2026-10-25 14:33:43'),(8,1,2,'Cold Coffee','Creamy rich blended chilled espresso topped with chocolate dust',60.00,55.00,1,'/images/food/cold-coffee.jpg',5,1,'2026-10-25 14:33:43'),(9,1,2,'Chocolate Cold Coffee','Signature cold coffee blended with melted dark chocolate sauce',70.00,65.00,1,'/images/food/choc-cold-coffee.jpg',6,1,'2026-10-25 14:33:43'),(10,1,2,'Iced Lemon Tea','Brewed black tea infused with real lemon zest and crushed ice',50.00,NULL,1,'/images/food/iced-tea.jpg',4,1,'2026-10-25 14:33:43'),(11,1,3,'Grilled Veg Sandwich','Toasted bread packed with cucumbers, tomatoes, capsicum, and spiced green chutney',65.00,60.00,1,'/images/food/grilled-veg-sandwich.jpg',8,1,'2026-10-25 14:33:43'),(12,1,3,'Cheese Corn Sandwich','Sweet golden corn and melting mozzarella grilled to golden perfection',75.00,70.00,1,'/images/food/cheese-corn-sandwich.jpg',8,1,'2026-10-25 14:33:43'),(13,1,3,'Paneer Tikka Sandwich','Spiced roasted paneer cubes with mint mayo in toasted bread',85.00,80.00,1,'/images/food/paneer-tikka-sandwich.jpg',10,1,'2026-10-25 14:33:43'),(14,1,3,'Club Veg Sandwich','Triple-decker layered toasted sandwich with cheese, veggies, and crisps',90.00,NULL,1,'/images/food/club-sandwich.jpg',10,1,'2026-10-25 14:33:43'),(15,1,4,'Classic Salted French Fries','Crispy golden potato fingers lightly seasoned with sea salt',60.00,55.00,1,'/images/food/salted-fries.jpg',6,1,'2026-10-25 14:33:43'),(16,1,4,'Peri Peri Fries','Crispy fries tossed in zesty African peri peri spice blend',70.00,65.00,1,'/images/food/peri-peri-fries.jpg',6,1,'2026-10-25 14:33:43'),(17,1,4,'Loaded Cheese Fries','Golden fries smothered in hot melted cheddar sauce and jalapenos',95.00,90.00,1,'/images/food/loaded-fries.jpg',8,1,'2026-10-25 14:33:43'),(18,1,5,'Veg Burger','Crispy spiced vegetable patty topped with lettuce, mayo, and tomato',75.00,70.00,1,'/images/food/veg-burger.jpg',10,1,'2026-10-25 14:33:43'),(19,1,5,'Paneer Burger','Golden breaded spiced paneer patty with creamy house dressing',95.00,90.00,1,'/images/food/paneer-burger.jpg',10,1,'2026-10-25 14:33:43'),(20,1,5,'Spicy Veg Roll','Whole wheat roll packed with spicy potato chunks and crisp onions',85.00,NULL,1,'/images/food/veg-roll.jpg',8,1,'2026-10-25 14:33:43'),(21,1,6,'Veg Nuggets (6 pcs)','Crunchy golden nuggets served with tangy dipping sauce',65.00,NULL,1,'/images/food/nuggets.jpg',7,1,'2026-10-25 14:33:43'),(22,1,6,'Cheese Balls (6 pcs)','Deep fried crispy cheese balls bursting with gooey melted cheese',80.00,75.00,1,'/images/food/cheese-balls.jpg',8,1,'2026-10-25 14:33:43'),(23,1,6,'Nachos with Cheese Dip','Crispy Mexican corn tortilla chips with hot melted cheese dip',85.00,NULL,1,'/images/food/nachos.jpg',5,1,'2026-10-25 14:33:43'),(24,1,6,'Garlic Bread with Cheese','Toasted herb baguette with garlic butter and melted mozzarella',80.00,75.00,1,'/images/food/garlic-bread.jpg',8,1,'2026-10-25 14:33:43'),(25,2,7,'Idli (2 pcs)','Steaming soft rice cakes served with sambar and two fresh chutneys',35.00,30.00,1,'/images/food/idli.jpg',4,1,'2026-10-25 14:33:43'),(26,2,7,'Ghee Roast Dosa','Golden crispy rice crepe smeared with fragrant pure ghee, sambar & chutneys',45.00,NULL,1,'/images/food/dosa.jpg',8,1,'2026-10-25 14:33:43'),(27,2,7,'Ven Pongal with Vada','Melt-in-mouth cumin & pepper tempered rice lentil delicacy with crispy vada',50.00,45.00,1,'/images/food/pongal.jpg',5,1,'2026-10-25 14:33:43'),(28,2,7,'Poori Masala (2 pcs)','Puffy deep-fried golden wheat breads served with spiced potato masala',45.00,NULL,1,'/images/food/poori.jpg',7,1,'2026-10-25 14:33:43'),(29,2,8,'Sambar Rice with Appalam','Traditional home-style spiced lentil rice tempered in ghee with crisp appalam',50.00,45.00,1,'/images/food/sambar-rice.jpg',5,1,'2026-10-25 14:33:43'),(30,2,8,'Curd Rice with Pickle','Cooling seasoned yogurt rice tempered with mustard, curry leaves & pomegranate',45.00,40.00,1,'/images/food/curd-rice.jpg',4,1,'2026-10-25 14:33:43'),(31,2,8,'Special Veg Biryani','Fragrant basmati rice slow-cooked with garden vegetables, served with onion raitha',80.00,75.00,1,'/images/food/veg-biryani.jpg',6,1,'2026-10-25 14:33:43'),(32,2,8,'Egg Rice','Fluffy rice stir-fried with scrambled eggs, onions, and southern spices',75.00,70.00,0,'/images/food/egg-rice.jpg',8,1,'2026-10-25 14:33:43'),(33,2,9,'Veg Kothu Parotta','Shredded flaky parottas tossed on hot tawa with spices, veggies, and salna',85.00,80.00,1,'/images/food/kothu-parotta.jpg',10,1,'2026-10-25 14:33:43'),(34,2,9,'Veg Fried Noodles','Wok-tossed noodles with shredded cabbage, carrots, capsicum, and soya sauce',70.00,65.00,1,'/images/food/veg-noodles.jpg',8,1,'2026-10-25 14:33:43'),(35,2,9,'Egg Fried Noodles','Wok-tossed Hakka noodles with egg, spring onions, and oriental spices',80.00,75.00,0,'/images/food/egg-noodles.jpg',9,1,'2026-10-25 14:33:43'),(36,2,10,'Crispy Veg Puff','Golden baked flaky pastry pocket packed with spiced potatoes and peas',20.00,NULL,1,'/images/food/veg-puff.jpg',3,1,'2026-10-25 14:33:43'),(37,2,10,'Special Egg Puff','Freshly baked flaky pastry with hard-boiled egg and savory onion gravy',25.00,NULL,0,'/images/food/egg-puff.jpg',3,1,'2026-10-25 14:33:43'),(38,2,10,'Sweet Jam Bun','Soft bakery sweet bun stuffed with mixed fruit jam and coconut shreds',25.00,NULL,1,'/images/food/jam-bun.jpg',2,1,'2026-10-25 14:33:43'),(39,2,10,'Fresh Cream Bun','Delicate fluffy bakery bun filled with sweet vanilla fresh cream',25.00,NULL,1,'/images/food/cream-bun.jpg',2,1,'2026-10-25 14:33:43'),(40,2,6,'Kurkure Masala Munch (Pack)','Spicy crunchy corn puffs packet',20.00,NULL,1,'/images/food/kurkure.jpg',1,1,'2026-10-25 14:33:43'),(41,2,6,'Lay\'s Magic Masala (Pack)','Classic Indian spiced potato chips packet',20.00,NULL,1,'/images/food/lays.jpg',1,1,'2026-10-25 14:33:43'),(42,2,6,'Dark Fantasy Choco Fills','Decadent cookies filled with molten chocolate centre',40.00,NULL,1,'/images/food/dark-fantasy.jpg',1,1,'2026-10-25 14:33:43'),(43,3,11,'Margherita Pizza (Regular)','Classic crust loaded with 100% real mozzarella cheese and herb tomato sauce',109.00,99.00,1,'/images/food/margherita.jpg',12,1,'2026-10-25 14:33:43'),(44,3,11,'Double Cheese Margherita','Loaded with extra gooey melted liquid cheese and mozzarella blend',199.00,189.00,1,'/images/food/double-cheese.jpg',14,1,'2026-10-25 14:33:43'),(45,3,11,'Farmhouse Pizza','Delightful combination of onion, crisp capsicum, grilled tomato, and mushroom',259.00,249.00,1,'/images/food/farmhouse.jpg',15,1,'2026-10-25 14:33:43'),(46,3,11,'Peppy Paneer Pizza','Chunky paneer cubes, crisp capsicum, and spicy red paprika',259.00,249.00,1,'/images/food/peppy-paneer.jpg',15,1,'2026-10-25 14:33:43'),(47,3,11,'Veg Extravaganza','Black olives, onion, capsicum, mushroom, corn, tomato, jalapeno & extra cheese',299.00,285.00,1,'/images/food/veg-extravaganza.jpg',15,1,'2026-10-25 14:33:43'),(48,3,11,'Golden Corn Pizza Mania','Sweet golden American corn with herbs and mozzarella cheese',89.00,NULL,1,'/images/food/golden-corn-pizza.jpg',10,1,'2026-10-25 14:33:43'),(49,3,11,'Garlic Breadsticks','Baked to golden crispness, brushed with garlic butter and Italian herbs',109.00,99.00,1,'/images/food/garlic-breadsticks.jpg',10,1,'2026-10-25 14:33:43'),(50,3,11,'Classic Stuffed Garlic Bread','Freshly baked bread stuffed with melted cheese, golden corn, and jalapenos',159.00,149.00,1,'/images/food/stuffed-garlic-bread.jpg',12,1,'2026-10-25 14:33:43'),(51,3,11,'Paneer Tikka Stuffed Garlic Bread','Filled with marinated paneer tikka, gooey cheese, and spicy mint drizzle',179.00,169.00,1,'/images/food/paneer-garlic-bread.jpg',12,1,'2026-10-25 14:33:43'),(52,3,11,'Taco Mexicana Veg','Crispy taco folded with harissa veg patty, cheese sauce, and veggies',139.00,129.00,1,'/images/food/taco-mexicana.jpg',10,1,'2026-10-25 14:33:43'),(53,3,11,'White Sauce Veg Pasta','Penne pasta tossed in velvety garlic cream sauce with sweet corn and olives',129.00,NULL,1,'/images/food/white-pasta.jpg',10,1,'2026-10-25 14:33:43'),(54,3,12,'Choco Lava Cake','Signature warm chocolate cake with molten flowing chocolate centre',109.00,99.00,1,'/images/food/choco-lava.jpg',5,1,'2026-10-25 14:33:43'),(55,3,12,'Chocolate Brownie','Fudgy rich baked chocolate brownie topped with chocolate drizzle',99.00,89.00,1,'/images/food/brownie.jpg',5,1,'2026-10-25 14:33:43'),(56,4,13,'Sweet Lime (Mosambi) Juice','Freshly squeezed sweet lime juice rich in Vitamin C, no artificial sugar',55.00,50.00,1,'/images/food/mosambi-juice.jpg',4,1,'2026-10-25 14:33:43'),(57,4,13,'Watermelon Juice','Pure thirst-quenching sweet watermelon juice served chilled',45.00,40.00,1,'/images/food/watermelon-juice.jpg',3,1,'2026-10-25 14:33:43'),(58,4,13,'Pomegranate (Anar) Juice','Freshly extracted pure ruby pomegranate pearls juice packed with antioxidants',75.00,70.00,1,'/images/food/pomegranate-juice.jpg',5,1,'2026-10-25 14:33:43'),(59,4,13,'ABC Detox Juice','The ultimate campus health booster combining crisp apple, fresh beetroot, and carrot',80.00,75.00,1,'/images/food/abc-juice.jpg',5,1,'2026-10-25 14:33:43'),(60,4,13,'Pineapple Juice','Tangy sweet tropical pineapple freshly pressed to order',55.00,50.00,1,'/images/food/pineapple-juice.jpg',4,1,'2026-10-25 14:33:43'),(61,4,14,'Fresh Sugarcane Juice','Crushed cold sugarcane juice served pure with lemon and crushed ice',35.00,30.00,1,'/images/food/sugarcane.jpg',3,1,'2026-10-25 14:33:43'),(62,4,14,'Sugarcane with Ginger & Mint','Fresh sugarcane juice infused with crushed root ginger and garden mint',40.00,35.00,1,'/images/food/sugarcane-ginger.jpg',3,1,'2026-10-25 14:33:43'),(63,4,14,'Traditional Nannari Sarbath','Cooling herbal nannari root extract mixed with fresh lime juice and chilled water',35.00,30.00,1,'/images/food/nannari.jpg',2,1,'2026-10-25 14:33:43'),(64,4,14,'Tender Coconut Water','Pure natural electrolyte tender coconut water served chilled',45.00,NULL,1,'/images/food/tender-coconut.jpg',2,1,'2026-10-25 14:33:43'),(65,5,15,'Classic Masala Maggi','The quintessential college favorite: 2-minute noodles cooked with secret masala',40.00,35.00,1,'/images/food/classic-maggi.jpg',6,1,'2026-10-25 14:33:43'),(66,5,15,'Cheese Masala Maggi','Hot spicy Maggi smothered in generous grated Amul cheese',55.00,50.00,1,'/images/food/cheese-maggi.jpg',7,1,'2026-10-25 14:33:43'),(67,5,15,'Egg Maggi','Spicy Maggi noodles tossed with fluffy scrambled egg and chopped onions',60.00,55.00,0,'/images/food/egg-maggi.jpg',8,1,'2026-10-25 14:33:43'),(68,5,15,'South Indian Filter Coffee','Authentic frothy Kumbakonam style chicory blended filter coffee',25.00,20.00,1,'/images/food/filter-coffee.jpg',3,1,'2026-10-25 14:33:43'),(69,5,15,'Masala Chai','Aromatic Indian tea brewed with freshly pounded ginger, cardamom, and whole milk',20.00,NULL,1,'/images/food/masala-tea.jpg',3,1,'2026-10-25 14:33:43'),(70,5,15,'Ginger Lemon Tea','Soothing hot black tea infused with ginger slices and lemon drops',20.00,NULL,1,'/images/food/ginger-tea.jpg',3,1,'2026-10-25 14:33:43'),(71,6,8,'Full South Indian Meals Thali','Unlimited rice, sambar, rasam, kootu, poriyal, appalam, curd & sweet',90.00,85.00,1,'/images/food/meals-thali.jpg',5,1,'2026-10-25 14:33:43'),(72,6,7,'Medu Vada (2 pcs)','Crispy golden lentil fritters served hot with coconut chutney and sambar',30.00,25.00,1,'/images/food/medu-vada.jpg',4,1,'2026-10-25 14:33:43'),(73,6,7,'Podi Thatte Idli','Thick Karnataka style flat idli tossed in spicy gun powder and melted ghee',45.00,40.00,1,'/images/food/thatte-idli.jpg',5,1,'2026-10-25 14:33:43'),(74,7,16,'Pani Puri (6 pcs)','Crisp puris stuffed with potato-chickpeas and filled with chilled mint water',40.00,35.00,1,'/images/food/pani-puri.jpg',4,1,'2026-10-25 14:33:43'),(75,7,16,'Special Sev Puri','Crispy flat papdis topped with spiced potatoes, tangy chutneys, and fine sev',50.00,45.00,1,'/images/food/sev-puri.jpg',5,1,'2026-10-25 14:33:43'),(76,7,16,'Mumbai Pav Bhaji','Thick mashed spiced vegetable curry served with two butter toasted pav buns',70.00,65.00,1,'/images/food/pav-bhaji.jpg',8,1,'2026-10-25 14:33:43'),(77,8,2,'Cafe Latte','Espresso shot topped with steamed milk and delicate foam art',70.00,65.00,1,'/images/food/latte.jpg',5,1,'2026-10-25 14:33:43'),(78,8,10,'Blueberry Muffin','Soft moist vanilla muffin studded with juicy wild blueberries',55.00,50.00,1,'/images/food/muffin.jpg',2,1,'2026-10-25 14:33:43'),(79,8,2,'Cold Coffee with Ice Cream','Creamy cold blended coffee crowned with a generous scoop of vanilla ice cream',85.00,80.00,1,'/images/food/coffee-icecream.jpg',5,1,'2026-10-25 14:33:43'),(80,9,19,'Vanilla Soft Serve Swirl','Creamy chilled vanilla soft serve swirl in crisp waffle cone',35.00,30.00,1,'/images/food/vanilla-cone.jpg',2,1,'2026-10-25 14:33:43'),(81,9,19,'Vanilla Chocolate-Dip Cone','Crisp cone filled with vanilla soft serve dipped in hardening Belgian chocolate',45.00,40.00,1,'/images/food/choc-dip-cone.jpg',2,1,'2026-10-25 14:33:43'),(82,9,19,'Butterscotch Crunch Cone','Butterscotch ice cream loaded with crunchy praline chunks',45.00,NULL,1,'/images/food/butterscotch-cone.jpg',2,1,'2026-10-25 14:33:43'),(83,9,19,'Vanilla-Chocolate Twist Soft Serve','Dual swirl of velvety vanilla and rich Dutch chocolate',40.00,35.00,1,'/images/food/twist-softserve.jpg',2,1,'2026-10-25 14:33:43'),(84,9,19,'Chocolate Ice Cream Cup','Rich chocolate ice cream cup served with wooden spoon',35.00,NULL,1,'/images/food/choc-cup.jpg',1,1,'2026-10-25 14:33:43'),(85,9,8,'Sambar Rice with Appalam','Wholesome home-style sambar rice tempered with mustard & ghee',50.00,45.00,1,'/images/food/sambar-rice.jpg',5,1,'2026-10-25 14:33:43'),(86,9,8,'Special Egg Rice','Fluffy rice stir fried with scrambled egg, onions and pepper',75.00,70.00,0,'/images/food/egg-rice.jpg',7,1,'2026-10-25 14:33:43'),(87,9,9,'Veg Hakka Noodles','Stir-fried noodles with crisp cabbage, capsicum and carrots',70.00,65.00,1,'/images/food/veg-noodles.jpg',8,1,'2026-10-25 14:33:43'),(88,9,3,'Special Bread Omelette','Toasted sandwich bread stuffed with double-egg spiced masala omelette',45.00,40.00,0,'/images/food/bread-omelette.jpg',6,1,'2026-10-25 14:33:43'),(89,9,10,'Crispy Egg Puff','Flaky golden bakery puff stuffed with boiled egg and onion gravy',25.00,NULL,0,'/images/food/egg-puff.jpg',2,1,'2026-10-25 14:33:43'),(90,9,12,'Dairy Milk Chocolate (Pack)','Smooth Cadbury Dairy Milk chocolate bar',40.00,NULL,1,'/images/food/dairy-milk.jpg',1,1,'2026-10-25 14:33:43'),(91,9,12,'Nestle KitKat (4 Finger)','Crispy wafer fingers covered in smooth milk chocolate',30.00,NULL,1,'/images/food/kitkat.jpg',1,1,'2026-10-25 14:33:43'),(92,10,20,'Classmate Long Record Notebook','Hardbound ruled record notebook 192 pages for labs and notes',65.00,60.00,1,'/images/food/record-notebook.jpg',1,1,'2026-10-25 14:33:43'),(93,10,20,'REC Engineering Exam Pad','Sturdy smooth acrylic clip exam writing pad',75.00,70.00,1,'/images/food/exam-pad.jpg',1,1,'2026-10-25 14:33:43'),(94,10,20,'Reynolds Ballpoint Pens (Pack of 3)','Smooth flow blue ballpoint pens for examinations',30.00,NULL,1,'/images/food/pens-pack.jpg',1,1,'2026-10-25 14:33:43'),(95,10,20,'Camlin Geometry Box','Precision compass, divider, protractor, set squares and ruler set',95.00,90.00,1,'/images/food/geometry-box.jpg',1,1,'2026-10-25 14:33:43'),(96,10,20,'Pastel Sticky Notes & Highlighter Set','Self-adhesive memo pads with neon chisel highlighter',45.00,NULL,1,'/images/food/sticky-notes.jpg',1,1,'2026-10-25 14:33:43'),(97,10,2,'Cavin\'s Chocolate Milkshake','Rich thick chocolate flavored sterilized milk tetra pack',40.00,35.00,1,'/images/food/cavins-choc.jpg',1,1,'2026-10-25 14:33:43'),(98,10,2,'Keventers Cold Coffee (Bottle)','Chilled classic hazelnut cold coffee bottle',65.00,60.00,1,'/images/food/keventers.jpg',1,1,'2026-10-25 14:33:43'),(99,10,2,'Frooti Fresh Mango Drink','Juicy mango drink with real Alphonso pulp',20.00,NULL,1,'/images/food/frooti.jpg',1,1,'2026-10-25 14:33:43'),(100,10,6,'Pringles Sour Cream & Onion','Crunchy stacked potato crisps canister',110.00,105.00,1,'/images/food/pringles.jpg',1,1,'2026-10-25 14:33:43'),(101,10,6,'Lay\'s India\'s Magic Masala','Crunchy spiced potato chips packet',20.00,NULL,1,'/images/food/lays.jpg',1,1,'2026-10-25 14:33:43'),(102,10,6,'Kurkure Masala Munch','Spicy corn and lentil crunchy curls',20.00,NULL,1,'/images/food/kurkure.jpg',1,1,'2026-10-25 14:33:43'),(103,10,12,'Cadbury Dairy Milk Silk','Creamier, smoother, velvet Cadbury silk bar',85.00,80.00,1,'/images/food/silk.jpg',1,1,'2026-10-25 14:33:43'),(104,11,18,'Egg Fried Rice','Wok-tossed basmati rice with scrambled egg, scallions, and soy spices',85.00,80.00,0,'/images/food/egg-fried-rice.jpg',10,1,'2026-10-25 14:33:43'),(105,11,18,'Gobi Fried Rice','Fragrant rice stir-fried with crispy cauliflower florets and celery',90.00,85.00,1,'/images/food/gobi-fried-rice.jpg',10,1,'2026-10-25 14:33:43'),(106,11,18,'Paneer Fried Rice','Wok-seared paneer cubes tossed with fluffy rice, carrots and spring onions',105.00,99.00,1,'/images/food/paneer-fried-rice.jpg',12,1,'2026-10-25 14:33:43'),(107,11,18,'Mushroom Fried Rice','Button mushrooms sauteed in dark soy sauce, white pepper and basmati rice',100.00,95.00,1,'/images/food/mushroom-fried-rice.jpg',10,1,'2026-10-25 14:33:43'),(108,11,18,'Egg Hakka Noodles','Stir-fried noodles with egg strands, shredded cabbage and mild spices',90.00,85.00,0,'/images/food/egg-noodles.jpg',10,1,'2026-10-25 14:33:43'),(109,11,18,'Paneer Schezwan Noodles','Fiery Schezwan noodles loaded with paneer cubes and red chilies',105.00,99.00,1,'/images/food/paneer-noodles.jpg',11,1,'2026-10-25 14:33:43'),(110,11,18,'Crispy Gobi Manchurian (Dry)','Battered deep fried cauliflower florets tossed in tangy garlic-ginger soy sauce',95.00,90.00,1,'/images/food/gobi-manchurian.jpg',10,1,'2026-10-25 14:33:43'),(111,11,18,'Spicy Paneer Manchurian','Golden paneer cubes tossed in spicy Indo-Chinese chili sauce with peppers',115.00,109.00,1,'/images/food/paneer-manchurian.jpg',12,1,'2026-10-25 14:33:43'),(112,11,18,'Mushroom Manchurian Gravy','Tender mushrooms simmered in thick aromatic Manchurian gravy',110.00,105.00,1,'/images/food/mushroom-manchurian.jpg',12,1,'2026-10-25 14:33:43'),(113,12,21,'Classic Masala Yippee','Signature non-sticky round noodles cooked with original magic masala',40.00,35.00,1,'/images/food/classic-yippee.jpg',6,1,'2026-10-25 14:33:43'),(114,12,21,'Cheese Blast Yippee','Hot steaming Yippee noodles smothered in velvety melted cheddar & mozzarella',60.00,55.00,1,'/images/food/cheese-yippee.jpg',7,1,'2026-10-25 14:33:43'),(115,12,21,'Schezwan Spicy Yippee','Fiery wok-tossed Yippee noodles with hot schezwan sauce and veggies',50.00,45.00,1,'/images/food/schezwan-yippee.jpg',6,1,'2026-10-25 14:33:43'),(116,12,21,'Peri-Peri Masala Yippee','Zesty African peri-peri spiced Yippee noodles with capsicum',55.00,50.00,1,'/images/food/peri-yippee.jpg',6,1,'2026-10-25 14:33:43'),(117,12,21,'Butter Tadka Yippee','Rich Amul butter tempered Yippee with aromatic garlic and green chilies',50.00,45.00,1,'/images/food/butter-yippee.jpg',6,1,'2026-10-25 14:33:43'),(118,12,21,'Double Masala Yippee','Extra spicy double sachet masala seasoned noodles with crunchy onion topping',45.00,40.00,1,'/images/food/double-masala-yippee.jpg',6,1,'2026-10-25 14:33:43'),(119,12,3,'Yippee Bread Omelette','Campus favorite fluffy egg omelette toasted inside golden bread slices',45.00,40.00,0,'/images/food/bread-omelette.jpg',6,1,'2026-10-25 14:33:43'),(120,12,3,'Grilled Cheese Sandwich','Golden grilled bread layered with spiced veggies and melted cheese',65.00,60.00,1,'/images/food/grilled-veg-sandwich.jpg',7,1,'2026-10-25 14:33:43'),(121,12,4,'Peri Peri French Fries','Crispy deep-fried potato fries dusted with tangy peri-peri seasoning',65.00,60.00,1,'/images/food/peri-peri-fries.jpg',6,1,'2026-10-25 14:33:43');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `queue_tokens`
--

DROP TABLE IF EXISTS `queue_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `queue_tokens` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `token_number` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `canteen_code` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `sequence_number` int NOT NULL,
  `qr_data` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `qr_image_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_called` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_id` (`order_id`),
  UNIQUE KEY `ix_queue_tokens_token_number` (`token_number`),
  CONSTRAINT `queue_tokens_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `queue_tokens`
--

LOCK TABLES `queue_tokens` WRITE;
/*!40000 ALTER TABLE `queue_tokens` DISABLE KEYS */;
INSERT INTO `queue_tokens` VALUES (1,1,'REC-BB-001','BB',1,'REC-TOKEN:REC-BB-001|ORD:REC-ORD-20261025-0001|CANTEEN:BB|TIME:1792938835','/images/qr/REC-BB-001.png',1,'2026-10-25 14:33:55'),(4,4,'REC-BB-004','BB',4,'REC-TOKEN:REC-BB-004|ORD:REC-ORD-20261025-0004|CANTEEN:BB|TIME:1792938873','/images/qr/REC-BB-004.png',0,'2026-10-25 14:34:33'),(6,6,'REC-DEMO-005','BB',5,'REC-TOKEN:REC-DEMO-005|ORD:REC-DEMO-20261025-0005|CANTEEN:BB|TIME:1792938874|DEMO:TRUE','/images/qr/REC-DEMO-005.png',1,'2026-10-25 14:34:35');
/*!40000 ALTER TABLE `queue_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'admin','System Administrator with full access to dashboards, canteens, inventory, and orders'),(2,'student','Student account for browsing menus, pre-ordering, and tracking queue tokens'),(3,'canteen_staff','Canteen operator for managing kitchen prep and QR ticket redemption');
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_roles`
--

DROP TABLE IF EXISTS `user_roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_roles` (
  `user_id` int NOT NULL,
  `role_id` int NOT NULL,
  PRIMARY KEY (`user_id`,`role_id`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `user_roles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_roles_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_roles`
--

LOCK TABLES `user_roles` WRITE;
/*!40000 ALTER TABLE `user_roles` DISABLE KEYS */;
INSERT INTO `user_roles` VALUES (1,1),(2,1),(3,2),(4,2);
/*!40000 ALTER TABLE `user_roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `student_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `department` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `batch` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `year` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'Bharath S (Admin)','bharath.s.2025.csd@rajalakshmi.edu.in','scrypt:32768:8:1$2iqFohRPkEkcifIF$1a3b148cb8fff924839c0179b227c77431a37511936b3017e52a0c4b63fb1159ef4e01a805f70b6d3207aa8f5085816cccd8fb90b7c715d282fbef09a7d01820','9876543210','251701009','Computer Science & Design',NULL,'2025',1,'2026-10-25 14:33:43'),(2,'Abdul Rahim U (Admin)','abdulrahim.u.2025.csd@rajalakshmi.edu.in','scrypt:32768:8:1$tVvCzrNBzU5PR9Wf$a496857e47647519a6361a3a3da86ec86f0f1d15984357bcc21cf38f972e8dfc75b822975c00d151257a1876274cb42074face3c43e3958c3c74196d6f0c58c0','9876543210','251701001','Computer Science & Design',NULL,'2025',1,'2026-10-25 14:33:43'),(3,'Kavitha R (Student)','student@rajalakshmi.edu.in','scrypt:32768:8:1$kh7on1awwO9NJhES$4bd6fa457b071110398874d4d96515989c4a8a1d76dcf82d4333631eb1350fbaeb1c4ab45e9eaf21c4294181c1a528f307271a23124923966afa3140addea705','9876543212','251701045','Computer Science & Engineering',NULL,'2025',1,'2026-10-25 14:33:43'),(4,'Antigravity Student','test.student@rajalakshmi.edu.in','scrypt:32768:8:1$VSLq3Kiy386X6f5Y$329d8ef5f38e4716ae65525df4c070b4bde076aeeb873b68c12cb3a906dd10a583c9a5f16e2406765fd31aa1115e482886d684d3e3d03cab3cfaa1cd76a3269c','9876543219','251701999','Computer Science & Design (CSD)','2025','1st Year (Semester 1 & 2)',1,'2026-10-25 14:33:55');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-10-25 20:06:49
