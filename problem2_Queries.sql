USE library;
-- F2.1 Change these values to try different searches. NULL means no limit.
SET @keyword = '%';

SET @min_price = NULL;

SET @max_price = NULL;

SET @category = NULL;

PREPARE search_books
FROM 'SELECT b.title,b.price,c.name AS category FROM BOOK b LEFT JOIN CATEGORY c ON c.category_id=b.category_id WHERE b.title LIKE ? ESCAPE ''!'' AND (? IS NULL OR b.price BETWEEN ? AND 99999999.99) AND (? IS NULL OR b.price BETWEEN 0 AND ?) AND (? IS NULL OR b.category_id=?) ORDER BY b.price,b.book_id';

EXECUTE search_books USING @keyword,
@min_price,
@min_price,
@max_price,
@max_price,
@category,
@category;

DEALLOCATE PREPARE search_books;
-- F2.2
SELECT
    b.title,
    b.price,
    b.publish_year,
    b.cover_filename,
    a.name AS author,
    COALESCE(p.name, 'Unspecified') AS publisher,
    COALESCE(c.name, 'Unspecified') AS category,
    EXISTS (
        SELECT 1
        FROM LOAN l
        WHERE
            l.book_id = b.book_id
            AND l.return_date IS NULL
    ) AS on_loan
FROM
    BOOK b
    JOIN AUTHOR a ON a.author_id = b.author_id
    LEFT JOIN PUBLISHER p ON p.publisher_id = b.publisher_id
    LEFT JOIN CATEGORY c ON c.category_id = b.category_id
ORDER BY c.name IS NULL, b.title, b.book_id;
-- F2.3a
SELECT
    c.name AS category,
    COUNT(b.book_id) AS books,
    AVG(b.price) AS average_price
FROM CATEGORY c
    LEFT JOIN BOOK b ON b.category_id = c.category_id
GROUP BY
    c.category_id,
    c.name
ORDER BY c.name;
-- F2.3b
SELECT a.name, COUNT(b.book_id) AS books
FROM AUTHOR a
    JOIN BOOK b ON b.author_id = a.author_id
GROUP BY
    a.author_id,
    a.name
HAVING
    COUNT(b.book_id) >= 2
ORDER BY a.name;
-- F2.3c
SELECT SUM(price) AS total, MIN(price) AS smallest, MAX(price) AS largest
FROM BOOK;
-- F2.4a
SELECT b.title, m.name AS member, l.loan_date
FROM LOAN l
    JOIN BOOK b ON b.book_id = l.book_id
    JOIN MEMBER m ON m.member_id = l.member_id
WHERE
    l.return_date IS NULL
ORDER BY l.loan_id;
-- F2.4b
SELECT m.name, m.email
FROM MEMBER m
    LEFT JOIN LOAN l ON l.member_id = m.member_id
WHERE
    l.loan_id IS NULL
ORDER BY m.member_id;
-- F2.4c
SELECT b.title
FROM BOOK b
    LEFT JOIN LOAN l ON l.book_id = b.book_id
WHERE
    l.loan_id IS NULL
ORDER BY b.book_id;
-- F2.5a
SELECT b.title, COUNT(l.loan_id) AS loans
FROM BOOK b
    JOIN LOAN l ON l.book_id = b.book_id
GROUP BY
    b.book_id,
    b.title
ORDER BY loans DESC, b.book_id
LIMIT 3;
-- F2.5b
SELECT m.name, COUNT(l.loan_id) AS loans
FROM MEMBER m
    JOIN LOAN l ON l.member_id = m.member_id
GROUP BY
    m.member_id,
    m.name
ORDER BY loans DESC, m.member_id
LIMIT 1;
-- F2.6a
SELECT a.name, COUNT(b.book_id) AS books
FROM AUTHOR a
    LEFT JOIN BOOK b ON b.author_id = a.author_id
GROUP BY
    a.author_id,
    a.name
ORDER BY a.author_id;
-- F2.6b
SELECT b.title, a.name AS author, p.name AS publisher, a.country
FROM
    BOOK b
    JOIN AUTHOR a ON a.author_id = b.author_id
    JOIN PUBLISHER p ON p.publisher_id = b.publisher_id
WHERE
    a.country = p.country
ORDER BY b.book_id;