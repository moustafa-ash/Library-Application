-- Additive setup for a new or Lab 3 library. Safe to repeat.
CREATE DATABASE IF NOT EXISTS library CHARACTER SET utf8mb4;

USE library;

CREATE TABLE IF NOT EXISTS AUTHOR (
    author_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    photo_filename VARCHAR(36)
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS PUBLISHER (
    publisher_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS CATEGORY (
    category_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS MEMBER (
    member_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    join_date DATE NOT NULL
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS BOOK (
    book_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    author_id INT NOT NULL,
    cover_filename VARCHAR(36),
    CONSTRAINT chk_book_price CHECK (price >= 0),
    CONSTRAINT fk_book_author FOREIGN KEY (author_id) REFERENCES AUTHOR (author_id) ON DELETE CASCADE
) ENGINE = InnoDB;

SET
    @ddl = IF(
        (
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE
                TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'BOOK'
                AND COLUMN_NAME = 'publish_year'
        ) = 0,
        'ALTER TABLE BOOK ADD COLUMN publish_year SMALLINT NULL',
        'DO 0'
    );

PREPARE upgrade_stmt FROM @ddl;

EXECUTE upgrade_stmt;

DEALLOCATE PREPARE upgrade_stmt;

SET
    @ddl = IF(
        (
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE
                TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'BOOK'
                AND COLUMN_NAME = 'publisher_id'
        ) = 0,
        'ALTER TABLE BOOK ADD COLUMN publisher_id INT NULL',
        'DO 0'
    );

PREPARE upgrade_stmt FROM @ddl;

EXECUTE upgrade_stmt;

DEALLOCATE PREPARE upgrade_stmt;

SET
    @ddl = IF(
        (
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE
                TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'BOOK'
                AND COLUMN_NAME = 'category_id'
        ) = 0,
        'ALTER TABLE BOOK ADD COLUMN category_id INT NULL',
        'DO 0'
    );

PREPARE upgrade_stmt FROM @ddl;

EXECUTE upgrade_stmt;

DEALLOCATE PREPARE upgrade_stmt;

SET
    @ddl = IF(
        (
            SELECT COUNT(*)
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE
                TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'BOOK'
                AND COLUMN_NAME = 'publisher_id'
                AND REFERENCED_TABLE_NAME IS NOT NULL
        ) = 0,
        'ALTER TABLE BOOK ADD CONSTRAINT fk_book_publisher FOREIGN KEY (publisher_id) REFERENCES PUBLISHER(publisher_id)',
        'DO 0'
    );

PREPARE upgrade_stmt FROM @ddl;

EXECUTE upgrade_stmt;

DEALLOCATE PREPARE upgrade_stmt;

SET
    @ddl = IF(
        (
            SELECT COUNT(*)
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE
                TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'BOOK'
                AND COLUMN_NAME = 'category_id'
                AND REFERENCED_TABLE_NAME IS NOT NULL
        ) = 0,
        'ALTER TABLE BOOK ADD CONSTRAINT fk_book_category FOREIGN KEY (category_id) REFERENCES CATEGORY(category_id)',
        'DO 0'
    );

PREPARE upgrade_stmt FROM @ddl;

EXECUTE upgrade_stmt;

DEALLOCATE PREPARE upgrade_stmt;

CREATE TABLE IF NOT EXISTS LOAN (
    loan_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    return_date DATE NULL,
    CONSTRAINT fk_loan_book FOREIGN KEY (book_id) REFERENCES BOOK (book_id) ON DELETE CASCADE,
    CONSTRAINT fk_loan_member FOREIGN KEY (member_id) REFERENCES MEMBER (member_id)
) ENGINE = InnoDB;