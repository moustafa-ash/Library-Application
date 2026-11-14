from flask import session


QUOTES = {
    "login": (
        ("There is no frigate like a book / To take us lands away.", "Emily Dickinson, A Book", "https://www.gutenberg.org/files/12242/12242-h/12242-h.htm"),
        ("I declare, after all, there is no enjoyment like reading!", "Jane Austen, Pride and Prejudice", "https://www.gutenberg.org/files/1342/1342-h/1342-h.htm"),
        ("Books are the windows through which the soul looks out.", "Henry Ward Beecher, The Book-lover", "https://www.gutenberg.org/cache/epub/47013/pg47013-images.html"),
        ("Books bring me friends where’er on earth I be", "Francis Bennoch, The Book-lover", "https://www.gutenberg.org/cache/epub/47013/pg47013-images.html"),
        ("The best books appeal to the deepest in us and answer the demand.", "A. Bronson Alcott, Concord Days", "https://www.gutenberg.org/files/46209/46209-h/46209-h.htm"),
    ),
    "home": (
        ("In a word, literature is my Utopia.", "Helen Keller, The Story of My Life", "https://www.gutenberg.org/files/2397/2397-h/2397-h.htm"),
        ("Books are the greatest and the most satisfactory of recreations.", "Edward Grey, Recreation", "https://www.gutenberg.org/cache/epub/17956/pg17956-images.html"),
        ("The pleasure one gets in reading is a sign of benefits received.", "Arthur E. Bostwick, Library Essays", "https://www.gutenberg.org/files/58241/58241-h/58241-h.htm"),
        ("Reading is the short cut into the heart of life.", "John Cotton Dana, Why Do We Need a Public Library?", "https://www.gutenberg.org/cache/epub/31760/pg31760-images.html"),
        ("One who has lived among his books will love them because they are his own.", "Charles and Mary Elton, The Great Book-Collectors", "https://www.gutenberg.org/files/18938/18938-h/18938-h.htm"),
    ),
}


def next_quote(page):
    index = (session.get("quote_index", -1) + 1) % len(QUOTES[page])
    session["quote_index"] = index
    text, author, url = QUOTES[page][index]
    return {"text": text, "author": author, "url": url}
