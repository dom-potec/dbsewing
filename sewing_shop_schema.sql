-- =============================================================
-- Sewing Shop Management System — Django-generated MySQL Schema
-- Equivalent to: python manage.py sqlmigrate shop 0001
-- Authors: Dominic Potec, Ali Al-Shaheeb, Ana Pintilie
-- =============================================================
--
-- To use with Django instead of running this SQL directly:
--   1. Place models.py in your app folder (e.g. shop/models.py)
--   2. Run:  python manage.py makemigrations shop
--   3. Run:  python manage.py migrate
--
-- This SQL mirrors what Django would generate from models.py.
-- =============================================================

-- ---------------------------------------------------------
-- 1. shop_customer
-- ---------------------------------------------------------
CREATE TABLE `shop_customer` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `first_name`    VARCHAR(100) NOT NULL,
    `last_name`     VARCHAR(100) NOT NULL,
    `email`         VARCHAR(255) NULL UNIQUE,
    `phone`         VARCHAR(30) NULL,
    `address`       LONGTEXT NULL,
    `notes`         LONGTEXT NULL,
    `created_at`    DATETIME(6) NOT NULL,
    `updated_at`    DATETIME(6) NOT NULL
) DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- 2. shop_employee
-- ---------------------------------------------------------
CREATE TABLE `shop_employee` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `first_name`    VARCHAR(100) NOT NULL,
    `last_name`     VARCHAR(100) NOT NULL,
    `role`          VARCHAR(100) NULL,
    `email`         VARCHAR(255) NULL UNIQUE,
    `phone`         VARCHAR(30) NULL,
    `is_active`     BOOL NOT NULL DEFAULT TRUE,
    `created_at`    DATETIME(6) NOT NULL,
    `updated_at`    DATETIME(6) NOT NULL
) DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- 3. shop_material
-- ---------------------------------------------------------
CREATE TABLE `shop_material` (
    `id`              BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `name`            VARCHAR(200) NOT NULL,
    `description`     LONGTEXT NULL,
    `color`           VARCHAR(100) NULL,
    `stock_quantity`  NUMERIC(10, 2) NOT NULL DEFAULT 0,
    `unit`            VARCHAR(30) NOT NULL DEFAULT 'metres',
    `cost_per_unit`   NUMERIC(10, 2) NULL,
    `created_at`      DATETIME(6) NOT NULL,
    `updated_at`      DATETIME(6) NOT NULL
) DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- 4. shop_order
-- ---------------------------------------------------------
CREATE TABLE `shop_order` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `customer_id`   BIGINT NOT NULL,
    `order_date`    DATE NOT NULL,
    `due_date`      DATE NULL,
    `status`        VARCHAR(20) NOT NULL DEFAULT 'received',
    `is_urgent`     BOOL NOT NULL DEFAULT FALSE,
    `observations`  LONGTEXT NULL,
    `created_at`    DATETIME(6) NOT NULL,
    `updated_at`    DATETIME(6) NOT NULL,

    CONSTRAINT `shop_order_customer_id_fk`
        FOREIGN KEY (`customer_id`) REFERENCES `shop_customer` (`id`)
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `idx_order_status`   ON `shop_order` (`status`);
CREATE INDEX `idx_order_due_date` ON `shop_order` (`due_date`);
CREATE INDEX `shop_order_customer_id_idx` ON `shop_order` (`customer_id`);

-- ---------------------------------------------------------
-- 5. shop_garment
-- ---------------------------------------------------------
CREATE TABLE `shop_garment` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `order_id`      BIGINT NOT NULL,
    `garment_type`  VARCHAR(150) NOT NULL,
    `description`   LONGTEXT NULL,
    `fabric`        VARCHAR(200) NULL,
    `color`         VARCHAR(100) NULL,
    `design_notes`  LONGTEXT NULL,
    `quantity`      INTEGER UNSIGNED NOT NULL DEFAULT 1,
    `unit_price`    NUMERIC(10, 2) NULL,
    `created_at`    DATETIME(6) NOT NULL,
    `updated_at`    DATETIME(6) NOT NULL,

    CONSTRAINT `shop_garment_order_id_fk`
        FOREIGN KEY (`order_id`) REFERENCES `shop_order` (`id`)
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `shop_garment_order_id_idx` ON `shop_garment` (`order_id`);

-- ---------------------------------------------------------
-- 6. shop_measurement
--    OneToOneField → garment (one set of measurements per garment)
-- ---------------------------------------------------------
CREATE TABLE `shop_measurement` (
    `id`               BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `garment_id`       BIGINT NOT NULL UNIQUE,
    `bust`             NUMERIC(6, 2) NULL,
    `waist`            NUMERIC(6, 2) NULL,
    `hips`             NUMERIC(6, 2) NULL,
    `shoulder_width`   NUMERIC(6, 2) NULL,
    `sleeve_length`    NUMERIC(6, 2) NULL,
    `inseam`           NUMERIC(6, 2) NULL,
    `body_length`      NUMERIC(6, 2) NULL,
    `neck`             NUMERIC(6, 2) NULL,
    `additional_notes` LONGTEXT NULL,
    `measured_at`      DATETIME(6) NOT NULL,

    CONSTRAINT `shop_measurement_garment_id_fk`
        FOREIGN KEY (`garment_id`) REFERENCES `shop_garment` (`id`)
) DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- 7. shop_workticket
--    OneToOneField → garment; tracks production lifecycle.
-- ---------------------------------------------------------
CREATE TABLE `shop_workticket` (
    `id`              BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `garment_id`      BIGINT NOT NULL UNIQUE,
    `assigned_to_id`  BIGINT NULL,
    `priority`        VARCHAR(10) NOT NULL DEFAULT 'medium',
    `current_stage`   VARCHAR(20) NOT NULL DEFAULT 'order_received',
    `deadline`        DATE NULL,
    `notes`           LONGTEXT NULL,
    `created_at`      DATETIME(6) NOT NULL,
    `updated_at`      DATETIME(6) NOT NULL,

    CONSTRAINT `shop_workticket_garment_id_fk`
        FOREIGN KEY (`garment_id`) REFERENCES `shop_garment` (`id`),

    CONSTRAINT `shop_workticket_assigned_to_id_fk`
        FOREIGN KEY (`assigned_to_id`) REFERENCES `shop_employee` (`id`)
        ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `idx_ticket_stage`    ON `shop_workticket` (`current_stage`);
CREATE INDEX `idx_ticket_priority` ON `shop_workticket` (`priority`);
CREATE INDEX `shop_workticket_assigned_to_id_idx` ON `shop_workticket` (`assigned_to_id`);

-- ---------------------------------------------------------
-- 8. shop_stagehistory
--    Audit log — records every production stage transition.
-- ---------------------------------------------------------
CREATE TABLE `shop_stagehistory` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `ticket_id`     BIGINT NOT NULL,
    `stage`         VARCHAR(20) NOT NULL,
    `changed_by_id` BIGINT NULL,
    `notes`         LONGTEXT NULL,
    `changed_at`    DATETIME(6) NOT NULL,

    CONSTRAINT `shop_stagehistory_ticket_id_fk`
        FOREIGN KEY (`ticket_id`) REFERENCES `shop_workticket` (`id`),

    CONSTRAINT `shop_stagehistory_changed_by_id_fk`
        FOREIGN KEY (`changed_by_id`) REFERENCES `shop_employee` (`id`)
        ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `shop_stagehistory_ticket_id_idx`     ON `shop_stagehistory` (`ticket_id`);
CREATE INDEX `shop_stagehistory_changed_by_id_idx` ON `shop_stagehistory` (`changed_by_id`);

-- ---------------------------------------------------------
-- 9. shop_ticketmaterial  (many-to-many through table)
--    Tracks which materials are consumed per work ticket.
-- ---------------------------------------------------------
CREATE TABLE `shop_ticketmaterial` (
    `id`            BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `ticket_id`     BIGINT NOT NULL,
    `material_id`   BIGINT NOT NULL,
    `quantity_used` NUMERIC(10, 2) NOT NULL,
    `notes`         LONGTEXT NULL,

    CONSTRAINT `shop_ticketmaterial_ticket_id_fk`
        FOREIGN KEY (`ticket_id`) REFERENCES `shop_workticket` (`id`),

    CONSTRAINT `shop_ticketmaterial_material_id_fk`
        FOREIGN KEY (`material_id`) REFERENCES `shop_material` (`id`)
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `shop_ticketmaterial_ticket_id_idx`   ON `shop_ticketmaterial` (`ticket_id`);
CREATE INDEX `shop_ticketmaterial_material_id_idx` ON `shop_ticketmaterial` (`material_id`);

-- ---------------------------------------------------------
-- 10. shop_delivery
--     Records pickup / delivery details per order.
-- ---------------------------------------------------------
CREATE TABLE `shop_delivery` (
    `id`              BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `order_id`        BIGINT NOT NULL,
    `delivery_date`   DATETIME(6) NULL,
    `received_by`     VARCHAR(200) NULL,
    `staff_id`        BIGINT NULL,
    `method`          VARCHAR(10) NOT NULL DEFAULT 'pickup',
    `observations`    LONGTEXT NULL,
    `missed_pickup`   BOOL NOT NULL DEFAULT FALSE,
    `created_at`      DATETIME(6) NOT NULL,

    CONSTRAINT `shop_delivery_order_id_fk`
        FOREIGN KEY (`order_id`) REFERENCES `shop_order` (`id`),

    CONSTRAINT `shop_delivery_staff_id_fk`
        FOREIGN KEY (`staff_id`) REFERENCES `shop_employee` (`id`)
        ON DELETE SET NULL
) DEFAULT CHARSET=utf8mb4;

CREATE INDEX `shop_delivery_order_id_idx` ON `shop_delivery` (`order_id`);
CREATE INDEX `shop_delivery_staff_id_idx` ON `shop_delivery` (`staff_id`);


-- =============================================================
-- v2 additions — alteration mode + service catalog
-- (see also: migrations.sql for the standalone diff to apply
--  on top of an existing v1 database)
-- =============================================================

-- ---------------------------------------------------------
-- 11. shop_servicetype — alteration price catalog
-- ---------------------------------------------------------
CREATE TABLE `shop_servicetype` (
    `id`                   BIGINT AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `name`                 VARCHAR(150)  NOT NULL UNIQUE,
    `description`          LONGTEXT      NULL,
    `default_price`        NUMERIC(10,2) NOT NULL,
    `average_minutes`      INTEGER UNSIGNED NULL,
    `requires_measurement` BOOL NOT NULL DEFAULT FALSE,
    `is_active`            BOOL NOT NULL DEFAULT TRUE,
    `created_at`           DATETIME(6)   NOT NULL,
    `updated_at`           DATETIME(6)   NOT NULL
) DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------
-- shop_garment — adds service_type FK + photo path
-- ---------------------------------------------------------
ALTER TABLE `shop_garment`
    ADD COLUMN `service_type_id` BIGINT       NULL AFTER `order_id`,
    ADD COLUMN `photo`           VARCHAR(100) NULL AFTER `unit_price`,
    ADD CONSTRAINT `shop_garment_service_type_id_fk`
        FOREIGN KEY (`service_type_id`) REFERENCES `shop_servicetype` (`id`);

CREATE INDEX `shop_garment_service_type_id_idx`
    ON `shop_garment` (`service_type_id`);

-- ---------------------------------------------------------
-- shop_workticket — adds mode + promised_at
-- ---------------------------------------------------------
ALTER TABLE `shop_workticket`
    ADD COLUMN `mode`        VARCHAR(15) NOT NULL DEFAULT 'bespoke'
                              AFTER `assigned_to_id`,
    ADD COLUMN `promised_at` DATETIME(6) NULL AFTER `deadline`;

CREATE INDEX `idx_ticket_mode` ON `shop_workticket` (`mode`);
