import re
from pathlib import Path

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
