import re
from decimal import Decimal
from pathlib import Path

import pymysql

from app.reports import LAB4_SQL, LAB5_REPORTS, LAB5_SQL, assignment_query
from tests import test_books_mysql


class Lab4MySQLTests(test_books_mysql.BookMySQLTests):
    def test_upgrade_from_lab3_preserves_records(self):
        name = self.database + '_old'
        with self.admin.cursor() as cursor:
            cursor.execute(f'CREATE DATABASE `{name}`')
            try:
                cursor.execute(f'USE `{name}`')
                cursor.execute('CREATE TABLE AUTHOR (author_id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, country VARCHAR(100) NOT NULL, photo_filename VARCHAR(36)) ENGINE=InnoDB')
                cursor.execute('CREATE TABLE BOOK (book_id INT PRIMARY KEY, title VARCHAR(255) NOT NULL, price DECIMAL(10,2) NOT NULL, author_id INT NOT NULL, cover_filename VARCHAR(36), CONSTRAINT fk_book_author FOREIGN KEY (author_id) REFERENCES AUTHOR(author_id) ON DELETE CASCADE) ENGINE=InnoDB')
                cursor.execute("INSERT INTO AUTHOR VALUES (1,'Existing','Egypt','photo.jpg')")
                cursor.execute("INSERT INTO BOOK VALUES (7,'Existing book',10,1,'cover.jpg')")
                script = (Path(__file__).resolve().parents[2] / 'problem2_DDL.sql').read_text(encoding='utf-8')
                script = re.sub(r'--[^\n]*', '', script)
                script = re.sub(r'\blibrary\b', name, script)
                for _ in range(2):
                    for statement in script.split(';'):
                        if statement.strip():
                            cursor.execute(statement)
                cursor.execute('SELECT book_id,cover_filename,publish_year,publisher_id,category_id FROM BOOK')
                self.assertEqual(cursor.fetchone(), (7, 'cover.jpg', None, None, None))
                cursor.execute('SELECT book_id, author, publisher, category FROM book_details')
                self.assertEqual(cursor.fetchone(), (7, 'Existing', None, None))
                cursor.execute('SELECT photo_filename FROM AUTHOR')
                self.assertEqual(cursor.fetchone()[0], 'photo.jpg')
            finally:
                cursor.execute(f'DROP DATABASE `{name}`')

    def test_pages_search_and_seed_cases(self):
        for page in ('search', 'catalogue', 'reports', 'loans', 'popular', 'authors'):
            with self.subTest(page=page):
                self.assertEqual(self.client.get('/library/' + page).status_code, 200)
        result = self.client.get('/library/search?min_price=15&max_price=15')
        self.assertIn(b'Pride and Prejudice', result.data)
        self.assertNotIn(b'Palace Walk', result.data)
        self.assertIn(b'Minimum price must not exceed', self.client.get('/library/search?min_price=20&max_price=10').data)
        self.assertIn(b'No results found', self.client.get('/library/search?keyword=%25').data)
        self.assertIn(b'No results found', self.client.get('/library/search?keyword=%27%20OR%201%3D1%20--').data)
        self.assertIn(b'Nour Samir', self.client.get('/library/loans').data)
        self.assertIn(b'Ahdaf Soueif', self.client.get('/library/authors').data)
        with self.client.session_transaction() as session:
            session.pop('user_id')
        self.assertTrue(self.client.get('/library/search').location.endswith('/login'))

    def test_scripts_repeat_upgrade_and_cascades(self):
        root = Path(__file__).resolve().parents[2]
        with self.admin.cursor() as cursor:
            cursor.execute(f'USE `{self.database}`')
            for filename in ('problem2_DDL.sql', 'problem2_Queries.sql'):
                script = (root / filename).read_text(encoding='utf-8')
                script = re.sub(r'--[^\n]*', '', script)
                script = re.sub(r'\blibrary\b', self.database, script)
                for statement in script.split(';'):
                    if statement.strip():
                        cursor.execute(statement)
                        cursor.fetchall()
            cursor.execute('DELETE FROM BOOK WHERE book_id=1')
            cursor.execute('SELECT COUNT(*) FROM LOAN WHERE book_id=1')
            self.assertEqual(cursor.fetchone()[0], 0)
            cursor.execute('DELETE FROM AUTHOR WHERE author_id=2')
            cursor.execute('SELECT COUNT(*) FROM LOAN WHERE book_id IN (4,5)')
            self.assertEqual(cursor.fetchone()[0], 0)

    def lab5_rows(self, label):
        return self.rows(assignment_query(label, LAB5_SQL))

    def test_lab5_pages_and_seed_results(self):
        home = self.client.get("/")
        for slug, (title, sections) in LAB5_REPORTS.items():
            with self.subTest(page=slug):
                path = "/library/" + slug
                self.assertIn(path.encode(), home.data)
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(title.encode(), response.data)
                for label, heading in sections:
                    self.assertIn(heading.encode(), response.data)
                    self.assertTrue(self.lab5_rows(label))

        prices = self.lab5_rows("F2.1")
        self.assertEqual([row["price"] for row in prices], [25, 22, 21, 20, 19])
        self.assertTrue(all(row["library_average_price"] == Decimal("18.75") for row in prices))
        for new_label, legacy_label in (("F2.2a", "F2.4c"), ("F2.2b", "F2.4b")):
            self.assertEqual(self.lab5_rows(new_label), self.rows(assignment_query(legacy_label, LAB4_SQL)))
        self.assertEqual(
            [(row["category"], row["title"]) for row in self.lab5_rows("F2.3a")],
            [("Fiction", "Palace of Desire"), ("History", "The Future of Culture"),
             ("Literature", "Sense and Sensibility")],
        )
        self.assertEqual(
            [row["title"] for row in self.lab5_rows("F2.3b")],
            ["Palace of Desire", "Sugar Street", "Palace Walk", "Sense and Sensibility", "Mansfield Park"],
        )
        self.assertEqual(self.lab5_rows("F2.4a"), [{"average_loans_per_member": Decimal("2.4")}])
        self.assertEqual([row["loans"] for row in self.lab5_rows("F2.4a-members")], [4, 3, 3])
        self.assertEqual(self.lab5_rows("F2.6a"), [{"country": name} for name in ("Egypt", "France", "UK", "USA")])
        self.assertEqual(self.lab5_rows("F2.6b"), [{"country": "Egypt"}, {"country": "UK"}])
        self.assertEqual(self.lab5_rows("F2.6c"), [{"country": "France"}])
        self.assertEqual(len(self.lab5_rows("F2.6d")), 10)

        with self.client.session_transaction() as session:
            session.pop("user_id")
        for slug in LAB5_REPORTS:
            with self.subTest(signed_out=slug):
                response = self.client.get("/library/" + slug)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.location.endswith("/login"))

    def test_lab5_reviews_and_tied_prices(self):
        reviews = {row["title"]: row for row in self.lab5_rows("F2.5a")}
        self.assertEqual(sum(row["reviews"] for row in reviews.values()), 8)
        for title, count, rating, label in (
            ("Palace Walk", 2, "4.5", "Excellent"),
            ("Palace of Desire", 2, "3.5", "Good"),
            ("Sugar Street", 2, "2.5", "Fair"),
            ("Emma", 0, "0", "No review"),
        ):
            self.assertEqual(reviews[title], {
                "title": title, "reviews": count, "average_rating": Decimal(rating), "rating_label": label,
            })
        above = self.lab5_rows("F2.5b")
        self.assertEqual([row["title"] for row in above], ["The Days", "Palace Walk"])
        self.assertTrue(all(row["overall_average_rating"] == Decimal("3.625") for row in above))

        with self.admin.cursor() as cursor:
            insert = "INSERT INTO REVIEW (book_id, member_id, rating, review_date) VALUES (%s, %s, %s, '2025-08-01')"
            for values, error_code in (
                ((1, 1, 5), 1062), ((1, 2, 0), 3819), ((1, 2, 6), 3819),
                ((999, 1, 3), 1452), ((1, 999, 3), 1452),
            ):
                with self.subTest(review=values):
                    with self.assertRaises(pymysql.MySQLError) as rejected:
                        cursor.execute(insert, values)
                    self.assertEqual(rejected.exception.args[0], error_code)
            cursor.execute("UPDATE BOOK SET price = 22 WHERE book_id = 3")
            fiction = [row["title"] for row in self.lab5_rows("F2.3a") if row["category"] == "Fiction"]
            self.assertEqual(fiction, ["Palace of Desire", "Sugar Street"])
            cursor.execute("DELETE FROM BOOK WHERE book_id = 1")
            self.assertFalse(self.rows("SELECT review_id FROM REVIEW WHERE book_id = 1"))
            cursor.execute("DELETE FROM AUTHOR WHERE author_id = 2")
            self.assertFalse(self.rows("SELECT review_id FROM REVIEW WHERE book_id IN (4, 5)"))
