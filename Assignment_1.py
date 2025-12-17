import streamlit as st
from datetime import datetime

# ================== Book Class ==================
class Book:
    def __init__(self, book_id, title, author, total_copies):
        self.__book_id = book_id
        self.__title = title
        self.__author = author
        self.__total_copies = total_copies
        self.__available_copies = total_copies

    # Getters (Encapsulation)
    def get_id(self):
        return self.__book_id

    def get_title(self):
        return self.__title

    def get_author(self):
        return self.__author

    def get_available(self):
        return self.__available_copies

    def get_total(self):
        return self.__total_copies

    def is_available(self):
        return self.__available_copies > 0

    def borrow(self):
        if self.is_available():
            self.__available_copies -= 1
            return True
        return False

    def return_book(self):
        if self.__available_copies < self.__total_copies:
            self.__available_copies += 1


# ================== User Class ==================
class User:
    def __init__(self, user_id, name):
        self.user_id = user_id
        self.name = name
        self.borrowed_books = {}
        self.borrow_history = []

    def borrow_book(self, book_id):
        self.borrowed_books[book_id] = datetime.now().strftime("%d-%m-%Y")
        self.borrow_history.append((book_id, "Borrowed"))

    def return_book(self, book_id):
        if book_id in self.borrowed_books:
            del self.borrowed_books[book_id]
            self.borrow_history.append((book_id, "Returned"))
            return True
        return False


# ================== Library Class ==================
class Library:
    def __init__(self):
        self.books = {}
        self.users = {}

    def add_book(self, book):
        self.books[book.get_id()] = book

    def get_or_create_user(self, user_id, name):
        if user_id not in self.users:
            self.users[user_id] = User(user_id, name)
        return self.users[user_id]

    def search_title(self, title):
        return [b for b in self.books.values() if title.lower() in b.get_title().lower()]

    def search_author(self, author):
        return [b for b in self.books.values() if author.lower() in b.get_author().lower()]

    def borrow_book(self, user, book_id):
        if book_id in self.books:
            book = self.books[book_id]
            if book.borrow():
                user.borrow_book(book_id)
                return True
        return False

    def return_book(self, user, book_id):
        if book_id in self.books:
            book = self.books[book_id]
            if user.return_book(book_id):
                book.return_book()
                return True
        return False


# ================== Streamlit UI ==================
st.set_page_config(page_title="Digital Library", page_icon="📚", layout="centered")
st.title("📚 Digital Library Management System")

if "library" not in st.session_state:
    st.session_state.library = Library()

library = st.session_state.library

menu = st.sidebar.radio(
    "Navigation",
    [
        "➕ Add Book",
        "🔍 Search",
        "📖 Borrow Book",
        "🔄 Return Book",
        "📚 View Library",
        "📊 Check Availability"
    ]
)

# ---------------- Add Book ----------------
if menu == "➕ Add Book":
    st.subheader("Add New Book")
    col1, col2 = st.columns(2)

    with col1:
        book_id = st.text_input("Book ID")
        title = st.text_input("Title")

    with col2:
        author = st.text_input("Author")
        total = st.number_input("Total Copies", min_value=1, step=1)

    if st.button("Add to Library"):
        library.add_book(Book(book_id, title, author, total))
        st.success("Book added successfully")

# ---------------- Search ----------------
elif menu == "🔍 Search":
    option = st.selectbox("Search By", ["Title", "Author"])
    keyword = st.text_input("Enter keyword")

    if keyword:
        results = library.search_title(keyword) if option == "Title" else library.search_author(keyword)
        for b in results:
            status = "Available" if b.is_available() else "Out of Stock"
            st.info(f"{b.get_title()} | {b.get_author()} | {status}")

# ---------------- Borrow Book ----------------
elif menu == "📖 Borrow Book":
    user_id = st.text_input("User ID")
    name = st.text_input("User Name")
    book_id = st.text_input("Book ID")

    if st.button("Borrow"):
        user = library.get_or_create_user(user_id, name)
        if library.borrow_book(user, book_id):
            st.success("Book borrowed successfully")
        else:
            st.error("Book not available")

# ---------------- Return Book ----------------
elif menu == "🔄 Return Book":
    user_id = st.text_input("User ID")
    name = st.text_input("User Name")
    book_id = st.text_input("Book ID")

    if st.button("Return"):
        user = library.get_or_create_user(user_id, name)
        if library.return_book(user, book_id):
            st.success("Book returned successfully")
        else:
            st.error("Invalid return")

# ---------------- View Library ----------------
elif menu == "📚 View Library":
    for b in library.books.values():
        st.write(
            f"📘 {b.get_title()} | {b.get_author()} "
            f"({b.get_available()}/{b.get_total()})"
        )

# ---------------- Availability ----------------
elif menu == "📊 Check Availability":
    book_id = st.text_input("Book ID")
    if book_id in library.books:
        b = library.books[book_id]
        st.metric("Available Copies", b.get_available())
    else:
        st.warning("Book not found")

