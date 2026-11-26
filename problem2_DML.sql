-- Fresh empty library only. Existing catalogs should use the lookup seed file.
USE library;

INSERT INTO
    AUTHOR (author_id, name, country)
VALUES (1, 'Naguib Mahfouz', 'Egypt'),
    (2, 'Taha Hussein', 'Egypt'),
    (3, 'Jane Austen', 'UK'),
    (4, 'Ahdaf Soueif', 'Egypt'),
    (5, 'Maryse Conde', 'France');

INSERT INTO
    PUBLISHER (publisher_id, name, country)
VALUES (1, 'Nile Press', 'Egypt'),
    (2, 'London Books', 'UK'),
    (3, 'Global Press', 'USA');

INSERT INTO
    CATEGORY (category_id, name)
VALUES (1, 'Fiction'),
    (2, 'History'),
    (3, 'Literature');

INSERT INTO
    BOOK (
        book_id,
        title,
        price,
        publish_year,
        author_id,
        publisher_id,
        category_id
    )
VALUES (
        1,
        'Palace Walk',
        18.00,
        1956,
        1,
        1,
        1
    ),
    (
        2,
        'Palace of Desire',
        22.00,
        1957,
        1,
        1,
        1
    ),
    (
        3,
        'Sugar Street',
        20.00,
        1957,
        1,
        3,
        1
    ),
    (
        4,
        'The Days',
        16.50,
        1929,
        2,
        1,
        3
    ),
    (
        5,
        'The Future of Culture',
        25.00,
        1938,
        2,
        1,
        2
    ),
    (
        6,
        'Pride and Prejudice',
        15.00,
        1813,
        3,
        2,
        1
    ),
    (
        7,
        'Emma',
        17.00,
        1815,
        3,
        2,
        1
    ),
    (
        8,
        'Persuasion',
        14.00,
        1817,
        3,
        2,
        1
    ),
    (
        9,
        'Sense and Sensibility',
        21.00,
        1811,
        3,
        3,
        3
    ),
    (
        10,
        'Mansfield Park',
        19.00,
        1814,
        3,
        2,
        3
    );

INSERT INTO
    MEMBER (
        member_id,
        name,
        email,
        join_date
    )
VALUES (
        1,
        'Mona Ali',
        'mona@example.com',
        '2025-01-01'
    ),
    (
        2,
        'Omar Hassan',
        'omar@example.com',
        '2025-02-01'
    ),
    (
        3,
        'Sara Ahmed',
        'sara@example.com',
        '2025-03-01'
    ),
    (
        4,
        'Ali Said',
        'ali@example.com',
        '2025-04-01'
    ),
    (
        5,
        'Nour Samir',
        'nour@example.com',
        '2025-05-01'
    );

INSERT INTO
    LOAN (
        loan_id,
        book_id,
        member_id,
        loan_date,
        return_date
    )
VALUES (
        1,
        1,
        1,
        '2025-01-02',
        '2025-01-09'
    ),
    (2, 1, 2, '2025-02-02', NULL),
    (
        3,
        1,
        3,
        '2025-03-02',
        '2025-03-09'
    ),
    (
        4,
        2,
        1,
        '2025-02-03',
        '2025-02-09'
    ),
    (
        5,
        2,
        2,
        '2025-03-03',
        '2025-03-09'
    ),
    (6, 3, 1, '2025-03-04', NULL),
    (
        7,
        3,
        3,
        '2025-04-04',
        '2025-04-10'
    ),
    (
        8,
        4,
        1,
        '2025-04-05',
        '2025-04-11'
    ),
    (
        9,
        5,
        2,
        '2025-05-05',
        '2025-05-11'
    ),
    (
        10,
        6,
        3,
        '2025-06-05',
        '2025-06-11'
    ),
    (11, 7, 4, '2025-07-05', NULL),
    (
        12,
        8,
        4,
        '2025-08-05',
        '2025-08-11'
    );

INSERT INTO REVIEW (book_id, member_id, rating, review_date)
VALUES
    (1, 1, 5, '2025-01-10'),
    (1, 3, 4, '2025-03-10'),
    (2, 1, 4, '2025-02-10'),
    (2, 2, 3, '2025-03-10'),
    (3, 1, 3, '2025-03-12'),
    (3, 3, 2, '2025-04-11'),
    (4, 1, 5, '2025-04-12'),
    (5, 2, 3, '2025-05-12');
