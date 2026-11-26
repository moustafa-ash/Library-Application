from decimal import Decimal, InvalidOperation
from pathlib import Path

import pymysql
from flask import Blueprint, abort, current_app, render_template, request

from .auth import login_required
from .db import get_connection

reports = Blueprint('reports', __name__, url_prefix='/library')

SECTIONS = {
    'catalogue': [('F2.2', 'Catalogue')],
    'reports': [('F2.3a', 'Books by category'), ('F2.3b', 'Authors with at least two books'), ('F2.3c', 'Library prices')],
    'loans': [('F2.4a', 'Active loans'), ('F2.4b', 'Members who never borrowed'), ('F2.4c', 'Books never borrowed')],
    'popular': [('F2.5a', 'Most borrowed books'), ('F2.5b', 'Most active member')],
    'authors': [('F2.6a', 'Books by author'), ('F2.6b', 'Authors and publishers from the same country')],
}


LAB5_REPORTS = {
    'above-average': ('Above the average', [('F2.1', 'Books priced above the library average')]),
    'never-borrowed': ('Never borrowed', [('F2.2a', 'Books never borrowed'), ('F2.2b', 'Members who never borrowed')]),
    'best-of-category': ('Best of the category', [
        ('F2.3a', 'Most expensive books by category'),
        ('F2.3b', 'Books priced above their category average'),
    ]),
    'active-members': ('Active members', [
        ('F2.4a', 'Average across all members'),
        ('F2.4a-members', 'Members above the average'),
        ('F2.4b', 'Authors with borrowed books'),
    ]),
    'reviews': ('Reviews', [('F2.5a', 'Book ratings'), ('F2.5b', 'Books rated above the overall average')]),
    'countries-and-people': ('Countries and people', [
        ('F2.6a', 'Author and publisher countries'),
        ('F2.6b', 'Countries with both authors and publishers'),
        ('F2.6c', 'Countries with authors only'),
        ('F2.6d', 'Authors and members'),
    ]),
}

ROOT = Path(__file__).resolve().parents[2]
LAB4_SQL = ROOT / 'website/database/lab4_queries.sql'
LAB5_SQL = ROOT / 'problem2_Queries.sql'


def assignment_query(label, source):
    content = source.read_text(encoding='utf-8')
    return content.split('-- ' + label + '\n', 1)[1].split(';', 1)[0].strip()


@reports.get('/<page>')
@login_required
def page(page):
    lab5_report = LAB5_REPORTS.get(page)
    if lab5_report is None and page not in SECTIONS and page != 'search':
        abort(404)
    errors = []
    sections = []
    categories = []
    try:
        with get_connection() as connection, connection.cursor() as cursor:
            if page == 'search':
                cursor.execute('SELECT category_id,name FROM CATEGORY ORDER BY name,category_id')
                categories = cursor.fetchall()
                values = []
                for field in ('min_price', 'max_price'):
                    raw = request.args.get(field, '').strip()
                    try:
                        number = Decimal(raw) if raw else None
                        if number is not None and (not number.is_finite() or number < 0 or number > Decimal('99999999.99') or number.as_tuple().exponent < -2):
                            raise ValueError
                    except (InvalidOperation, ValueError):
                        errors.append('Enter prices from 0 to 99999999.99 with at most two decimal places.')
                        number = None
                    values.append(number)
                minimum, maximum = values
                if minimum is not None and maximum is not None and minimum > maximum:
                    errors.append('Minimum price must not exceed maximum price.')
                category = request.args.get('category', '').strip()
                if category and not any(str(row['category_id']) == category for row in categories):
                    errors.append('Choose an available category.')
                if not errors:
                    keyword = request.args.get('keyword', '').strip()
                    keyword = '%' + keyword.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'
                    cursor.execute('SET @keyword=%s, @minimum=%s, @maximum=%s, @category=%s', (keyword, minimum, maximum, int(category) if category else None))
                    cursor.execute("PREPARE search_books FROM 'SELECT b.title,b.price,COALESCE(c.name,''Unspecified'') AS category FROM BOOK b LEFT JOIN CATEGORY c ON c.category_id=b.category_id WHERE b.title LIKE ? ESCAPE ''!'' AND (? IS NULL OR b.price BETWEEN ? AND 99999999.99) AND (? IS NULL OR b.price BETWEEN 0 AND ?) AND (? IS NULL OR b.category_id=?) ORDER BY b.price,b.book_id'")
                    try:
                        cursor.execute('EXECUTE search_books USING @keyword,@minimum,@minimum,@maximum,@maximum,@category,@category')
                        sections.append(('Results', cursor.fetchall()))
                    finally:
                        cursor.execute('DEALLOCATE PREPARE search_books')
            else:
                definitions = lab5_report[1] if lab5_report else SECTIONS[page]
                source = LAB5_SQL if lab5_report else LAB4_SQL
                for label, heading in definitions:
                    cursor.execute(assignment_query(label, source))
                    sections.append((heading, cursor.fetchall()))
    except pymysql.MySQLError:
        current_app.logger.exception('Library query failed')
        return render_template('error.html', code=503, heading='Library unavailable', message='Check the library database setup.'), 503
    if page == 'catalogue':
        books = sections[0][1]
        availability = request.args.get('availability')
        if availability in ('available', 'loaned'):
            books = [book for book in books if bool(book['on_loan']) == (availability == 'loaned')]
        return render_template('catalogue.html', books=books, availability=availability)
    return render_template('reports.html', page=page, sections=sections, categories=categories, errors=errors,
                           report_title=lab5_report[0] if lab5_report else None)
