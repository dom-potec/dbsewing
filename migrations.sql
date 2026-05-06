-- =============================================================
-- Sewing Shop — schema migration v2
-- Adds alteration mode + service catalog + photo + promised_at
-- =============================================================
--
-- Apply ONE of:
--   (a) From the Python venv:    python manage.py migrate
--   (b) Direct MySQL CLI:         mysql -u sewing_user -p sewing_shop < migrations.sql
--
-- Equivalent to migration shop/0002_alteration_mode.py.
-- =============================================================

-- ---------------------------------------------------------
-- 1) New table: shop_servicetype
-- ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS `shop_servicetype` (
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
-- 2) shop_garment — add service_type + photo
-- ---------------------------------------------------------
ALTER TABLE `shop_garment`
    ADD COLUMN `service_type_id` BIGINT       NULL AFTER `order_id`,
    ADD COLUMN `photo`           VARCHAR(100) NULL AFTER `unit_price`;

ALTER TABLE `shop_garment`
    ADD CONSTRAINT `shop_garment_service_type_id_fk`
        FOREIGN KEY (`service_type_id`)
        REFERENCES  `shop_servicetype` (`id`);

CREATE INDEX `shop_garment_service_type_id_idx`
    ON `shop_garment` (`service_type_id`);


-- ---------------------------------------------------------
-- 3) shop_workticket — add mode + promised_at
-- ---------------------------------------------------------
ALTER TABLE `shop_workticket`
    ADD COLUMN `mode`        VARCHAR(15) NOT NULL DEFAULT 'bespoke'
                              AFTER `assigned_to_id`,
    ADD COLUMN `promised_at` DATETIME(6) NULL AFTER `deadline`;

CREATE INDEX `idx_ticket_mode` ON `shop_workticket` (`mode`);


-- ---------------------------------------------------------
-- 4) Mark Django's migration table so it knows v2 is applied
-- ---------------------------------------------------------
INSERT INTO `django_migrations` (`app`, `name`, `applied`)
VALUES ('shop', '0002_alteration_mode', NOW(6));


-- ---------------------------------------------------------
-- 5) (Optional) Seed the service catalog with common alterations
-- ---------------------------------------------------------
INSERT INTO `shop_servicetype`
    (`name`, `description`, `default_price`, `average_minutes`,
     `requires_measurement`, `is_active`, `created_at`, `updated_at`)
VALUES
  ('Hem trousers',                 'Shorten or re-hem trouser legs.',         15.00,  30, FALSE, TRUE, NOW(6), NOW(6)),
  ('Hem skirt / dress',            'Shorten skirt or dress hem.',             18.00,  40, FALSE, TRUE, NOW(6), NOW(6)),
  ('Take in waist (trousers)',     'Take in trouser waistband.',              22.00,  45, TRUE,  TRUE, NOW(6), NOW(6)),
  ('Take in dress (sides)',        'Take in dress along the side seams.',     30.00,  60, TRUE,  TRUE, NOW(6), NOW(6)),
  ('Replace zipper (trousers)',    'Standard YKK zipper replacement.',        20.00,  40, FALSE, TRUE, NOW(6), NOW(6)),
  ('Replace zipper (dress)',       'Invisible zipper replacement.',           28.00,  60, FALSE, TRUE, NOW(6), NOW(6)),
  ('Shorten sleeves (jacket)',     'Shorten jacket sleeves and reset cuff.',  25.00,  45, TRUE,  TRUE, NOW(6), NOW(6)),
  ('Replace lining (jacket)',      'Full lining replacement.',                55.00, 120, FALSE, TRUE, NOW(6), NOW(6)),
  ('Patch / mend tear',            'Hand-mend small tears and snags.',        12.00,  20, FALSE, TRUE, NOW(6), NOW(6)),
  ('Custom-made garment (intake)', 'Bespoke intake — quote varies.',         150.00,  60, TRUE,  TRUE, NOW(6), NOW(6));
