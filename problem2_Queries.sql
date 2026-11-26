USE library;

-- F2.1
SELECT title, price, (SELECT AVG(price) FROM book_details) AS library_average_price
FROM book_details
WHERE price > (SELECT AVG(price) FROM book_details)
ORDER BY price DESC, book_id;

-- F2.2a
SELECT b.title
FROM BOOK b
WHERE NOT EXISTS (SELECT 1 FROM LOAN l WHERE l.book_id = b.book_id)
ORDER BY b.book_id;

-- F2.2b
SELECT m.name, m.email
FROM MEMBER m
WHERE NOT EXISTS (SELECT 1 FROM LOAN l WHERE l.member_id = m.member_id)
ORDER BY m.member_id;

-- F2.3a
SELECT b.category, b.title, b.price
FROM book_details b
WHERE b.price = (
    SELECT MAX(peer.price)
    FROM book_details peer
    WHERE peer.category_id = b.category_id
)
ORDER BY b.category, b.title, b.book_id;

-- F2.3b
SELECT b.category, b.title, b.price, (
    SELECT AVG(peer.price)
    FROM book_details peer
    WHERE peer.category_id = b.category_id
) AS category_average_price
FROM book_details b
WHERE b.price > (
    SELECT AVG(peer.price)
    FROM book_details peer
    WHERE peer.category_id = b.category_id
)
ORDER BY b.category, b.price DESC, b.book_id;

-- F2.4a
SELECT AVG(member_loans.loan_count) AS average_loans_per_member
FROM (
    SELECT COUNT(l.loan_id) AS loan_count
    FROM MEMBER m
    LEFT JOIN LOAN l ON l.member_id = m.member_id
    GROUP BY m.member_id
) AS member_loans;

-- F2.4a-members
SELECT m.name AS member, COUNT(l.loan_id) AS loans
FROM MEMBER m
LEFT JOIN LOAN l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > (
    SELECT AVG(member_loans.loan_count)
    FROM (
        SELECT COUNT(member_loan.loan_id) AS loan_count
        FROM MEMBER member_row
        LEFT JOIN LOAN member_loan ON member_loan.member_id = member_row.member_id
        GROUP BY member_row.member_id
    ) AS member_loans
)
ORDER BY loans DESC, m.name, m.member_id;

-- F2.4b
SELECT a.name AS author
FROM AUTHOR a
WHERE EXISTS (
    SELECT 1
    FROM BOOK b
    JOIN LOAN l ON l.book_id = b.book_id
    WHERE b.author_id = a.author_id
)
ORDER BY a.name, a.author_id;

-- F2.5a
SELECT
    b.title,
    COUNT(r.review_id) AS reviews,
    COALESCE(AVG(r.rating), 0) AS average_rating,
    CASE
        WHEN COUNT(r.review_id) = 0 THEN 'No review'
        WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
        WHEN AVG(r.rating) >= 3.5 THEN 'Good'
        ELSE 'Fair'
    END AS rating_label
FROM BOOK b
LEFT JOIN REVIEW r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY b.title, b.book_id;

-- F2.5b
SELECT
    b.title,
    AVG(r.rating) AS average_rating,
    (SELECT AVG(rating) FROM REVIEW) AS overall_average_rating
FROM BOOK b
JOIN REVIEW r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM REVIEW)
ORDER BY average_rating DESC, b.title, b.book_id;

-- F2.6a
SELECT country FROM AUTHOR
UNION
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6b
SELECT country FROM AUTHOR
INTERSECT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6c
SELECT country FROM AUTHOR
EXCEPT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6d
SELECT name, 'Author' AS type FROM AUTHOR
UNION ALL
SELECT name, 'Member' AS type FROM MEMBER
ORDER BY name, type;
