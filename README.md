# Library Application — Database Lab 4, Part II

## 1. Project description

A shared library application built with **Flask, Jinja, plain CSS, minimal JavaScript, PyMySQL, and MySQL**. Users can manage books and authors and explore the library's catalogue, reports, and loans.

Each book belongs to an author. Deleting an author also deletes their books and removes the related image files. Library records are shared between authenticated users.

The library database contains authors, publishers, categories, books, members, and loans. Authentication accounts are stored separately in `registration.users`, so existing Lab 2 accounts can be reused.

## 2. Contributors

| Name | ID | Contributions |
| --- | --- | --- |
| Moustafa Mohamed | 2304252 | Books CRUD and covers, BOOK schema/seeds, app configuration/database setup, shared image helper, book/helper tests, backend documentation |
| Ibrahim Hossam | 2304248 | Authors CRUD and photos, AUTHOR schema/seeds, authentication, shared layout/themes, protected media, upload handling, author/cascade tests |

## 3. Run the project

**Required:** Windows PowerShell, Git, Python 3.14, and MySQL 8.4 with `mysql` on PATH.

### Step 1 — Clone

```powershell
git clone https://github.com/moustafa-ash/Library-Application.git
Set-Location Library-Application
```

### Step 2 — Install dependencies

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r website/requirements.txt
```

### Step 3 — Configure

```powershell
if (-not (Test-Path website/.env)) {
    Copy-Item website/.env.example website/.env
}

.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
notepad website/.env
```

Enter your MySQL credentials and the generated secret. Keep `.env` private.

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=library
AUTH_DB_NAME=registration
SECRET_KEY=paste_your_generated_secret_here
```

### Step 4 — Set up MySQL

If stopped, start the service in **administrator PowerShell**. Use your service name if different:

```powershell
Get-Service -Name "*MySQL*"
Start-Service -Name "MySQL84"
```

From the repository root, connect using your `.env` settings. Replace `root` with your username:

```powershell
mysql --host=localhost --port=3306 --user=root --password
```

For a **new catalog**, run inside the MySQL client:

```sql
SOURCE website/database/auth.sql;
SOURCE problem2_DDL.sql;
SOURCE problem2_DML.sql;

SELECT COUNT(*) AS authors FROM library.AUTHOR;
SELECT COUNT(*) AS books FROM library.BOOK;
EXIT;
```

Expected: **4 authors, 3 publishers, 3 categories, 10 books, 5 members and 12 loans**. In DBeaver, execute the same three files in that order. Run `problem2_Queries.sql` to see the queries for pages F2.1–F2.6.

<details>
<summary>Existing catalog</summary>

Back up the existing library database before upgrading. If `AUTHOR.country` is missing, run this once:

```sql
SOURCE website/database/add_author_country.sql;
```

Existing countries become `Unknown`; update them through **Browse authors**.

Run `SOURCE problem2_DDL.sql;` to add the Lab 4 tables and book columns. For an existing Lab 3 catalog, run `SOURCE website/database/lab4_lookup.sql;` once to add publisher and category choices. Do not run the full seed file against existing records. Existing books keep their images and have unspecified publisher, category and year until edited. The schema script can be run again safely.

</details>

### Step 5 — Run Flask

Back in the repository-root PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe -m flask --app website/run.py check-db
.\.venv\Scripts\python.exe -m flask --app website/run.py run
```

Open **<http://127.0.0.1:5000>** and register or log in. Stop Flask with **Ctrl+C**.

From the home page, open **Search books**, **Catalogue**, **Reports**, **Loans**, **Most borrowed**, and **Authors and books**. Search accepts any combination of title, price range and category. The search uses a server-side MySQL prepared statement with bound values.

<details>
<summary>Tests</summary>

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s website/tests -t website
```

MySQL integration tests require a separately configured disposable test database; otherwise they are skipped. The test summary reports the number skipped.

</details>

## 4. Features

| Category | Implemented features |
| --- | --- |
| Authentication and security | Registration, login/logout, hashed passwords, server-side sessions, protected pages/media, CSRF-protected writes, parameterized SQL, and escaped template output. |
| Book management | Shared book table with ID, title, price, and author ID; add, edit, and delete books; author selector; validation; unchanged-update support; delete confirmation. |
| Author management | Shared author table with ID, name, and country; add, edit, and delete authors; validation; confirmation before cascading book deletion; related photo/cover cleanup. |
| Images | Optional book covers and author photos; preview and thumbnails; retain or replace images; JPG/JPEG, PNG, and WebP checks; 5 MiB/file, 6 MiB/request, and 20-million-pixel limits; normalized JPEG storage; protected serving; readable missing-image states; oversized-upload recovery. |
| Library views and interface | Search by title, price, and category; catalogue with availability filters; reports, loans, most-borrowed statistics, and author/publisher views. Light and dark themes, responsive forms and tables, and rotating reading quotes on login and home. |

## 5. Screenshots

These screenshots show the current application rendered with fictional demo records in an isolated session. Report values are sample data; no real account or member details are shown.

### Authentication and home

**Log in**

![Log in page](screenshots/current/login.png)

**Create account**

![Create account page](screenshots/current/register.png)

**Home**

![Home page](screenshots/current/home.png)

### Books and authors

**Books**

![Books page](screenshots/current/books.png)

**Add book**

![Add book page](screenshots/current/add-book.png)

**Edit book**

![Edit book page](screenshots/current/edit-book.png)

**Delete book**

![Delete book page](screenshots/current/delete-book.png)

**Authors**

![Authors page](screenshots/current/authors.png)

**Add author**

![Add author page](screenshots/current/add-author.png)

**Edit author**

![Edit author page](screenshots/current/edit-author.png)

**Delete author**

![Delete author page](screenshots/current/delete-author.png)

### Catalogue and reports

**Catalogue**

![Catalogue page](screenshots/current/catalogue.png)

**Search books**

![Search books page](screenshots/current/search.png)

**Reports**

![Reports page](screenshots/current/reports.png)

**Loans**

![Loans page](screenshots/current/loans.png)

**Most borrowed**

![Most borrowed page](screenshots/current/popular.png)

**Authors and books**

![Authors and books page](screenshots/current/authors-and-books.png)

### Local demonstration image credits

Some local catalog covers and the Salma Nassar and Stratis Tsirkas author cards remain illustrative, not official covers or photographs. The images are stored locally and are not included in the SQL seed.

- Naguib Mahfouz: unknown photographer, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Naguib_Mahfouz_HR.jpg), public domain as stated on the source page; converted to JPEG.
- Taha Hussein: [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:TahaHussein.jpg), public domain as stated on the source page; converted to JPEG.
- Ahdaf Soueif: Ramesh Lalwani, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ahdaf_Souief.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); converted to JPEG.

The local demonstration catalog also includes Romanian books by Mihail Sebastian and Mihail Sadoveanu, and Alexandria-related fiction by Lawrence Durrell and Stratis Tsirkas. The seven added books have a placeholder price of 100.00; some images are illustrative. These local records and uploads are separate from the fresh-install assignment seed.

The generated reading-room illustration is used as the login hero. The Old Standard TT font is distributed under its license in `website/app/static/art/OFL-OldStandardTT.txt`.

Additional local image credits:

- Ten book-cover images are sourced from [Open Library](https://openlibrary.org/); cover artwork belongs to its respective rights holders. The covers depict specific editions, while publisher and year fields may be unspecified.
- Mihail Sebastian: unknown photographer, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mihail_Sebastian_T.jpg), marked public domain; converted to JPEG.
- Mihail Sadoveanu: unknown photographer, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mihail_Sadoveanu_1930.jpg), marked public domain; converted to JPEG.
- Lawrence Durrell: unknown photographer, Basque Government / Lur encyclopedia via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Lawrence_Durrell.png), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/); cropped at source and converted to JPEG.
- The Tangerine font is distributed under `website/app/static/art/OFL-Tangerine.txt`.
