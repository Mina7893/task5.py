import json
import os

DATA_FILE = "library_data.json"

# ---------------------------
# Book Class
# ---------------------------
class Book:
    def __init__(self, title, author, isbn, available=True):
        self.title = title
        self.author = author
        self._isbn = isbn
        self.available = available

    @property
    def isbn(self):
        return self._isbn

    @isbn.setter
    def isbn(self, value):
        if not value.strip():
            raise ValueError("ISBN cannot be empty.")
        self._isbn = value

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "isbn": self._isbn,
            "available": self.available
        }

    @staticmethod
    def from_dict(data):
        return Book(
            data["title"],
            data["author"],
            data["isbn"],
            data["available"]
        )

    def __str__(self):
        status = "Available" if self.available else "Not Available"
        return f"{self.title} by {self.author} | ISBN: {self._isbn} | {status}"


# ---------------------------
# Member Class
# ---------------------------
class Member:
    MAX_BORROW_LIMIT = 3

    def __init__(self, name):
        self.name = name
        self.borrowed_books = []

    def borrow_book(self, book, library):
        if len(self.borrowed_books) >= Member.MAX_BORROW_LIMIT:
            print("Borrow limit reached.")
            return

        if not book.available:
            print("Book not available.")
            return

        book.available = False
        self.borrowed_books.append(book)
        library.save_books()
        print(f"{self.name} borrowed '{book.title}'.")

    def return_book(self, book, library):
        if book not in self.borrowed_books:
            print("You didn't borrow this book.")
            return

        book.available = True
        self.borrowed_books.remove(book)
        library.save_books()
        print(f"{self.name} returned '{book.title}'.")


# ---------------------------
# StaffMember Class (Inheritance)
# ---------------------------
class StaffMember(Member):
    def __init__(self, name, staff_id):
        super().__init__(name)
        self.staff_id = staff_id

    def add_book(self, book, library):
        # Prevent duplicate ISBN
        for existing_book in library.books:
            if existing_book.isbn == book.isbn:
                print("Error: Book with this ISBN already exists.")
                return
        library.books.append(book)
        library.save_books()
        print(f"Staff {self.name} added '{book.title}'.")

    def remove_book(self, isbn, library):
        for book in library.books:
            if book.isbn == isbn:
                if not book.available:
                    print("Cannot remove a borrowed book.")
                    return
                library.books.remove(book)
                library.save_books()
                print(f"Staff {self.name} removed '{book.title}'.")
                return
        print("Book not found.")


# ---------------------------
# Library Class
# ---------------------------
class Library:
    def __init__(self):
        self.books = []
        self.load_books()

    def load_books(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.books = [Book.from_dict(b) for b in data]

    def save_books(self):
        with open(DATA_FILE, "w") as f:
            json.dump([b.to_dict() for b in self.books], f, indent=4)

    def search_book(self, title):
        for book in self.books:
            if book.title.lower() == title.lower():
                print(book)
                return book
        print("Book not found.")
        return None

    def show_books(self):
        if not self.books:
            print("Library is empty.")
            return
        print("\nLibrary Collection:")
        for book in self.books:
            print(book)


# ---------------------------
# CLI Interactive System
# ---------------------------
def main():
    library = Library()
    member = Member("Ahmed")
    staff = StaffMember("Admin", "STF1")

    while True:
        print("\n===== Library System =====")
        print("1. Add Book (Staff)")
        print("2. Remove Book (Staff)")
        print("3. Show All Books")
        print("4. Search Book")
        print("5. Borrow Book")
        print("6. Return Book")
        print("7. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            title = input("Title: ")
            author = input("Author: ")
            isbn = input("ISBN: ")
            if not isbn.strip():
                print("ISBN cannot be empty.")
                continue
            book = Book(title, author, isbn)
            staff.add_book(book, library)

        elif choice == "2":
            isbn = input("ISBN to remove: ")
            staff.remove_book(isbn, library)

        elif choice == "3":
            library.show_books()

        elif choice == "4":
            title = input("Title to search: ")
            library.search_book(title)

        elif choice == "5":
            isbn = input("ISBN to borrow: ")
            book = next((b for b in library.books if b.isbn == isbn), None)
            if book:
                member.borrow_book(book, library)
            else:
                print("Book not found.")

        elif choice == "6":
            isbn = input("ISBN to return: ")
            book = next((b for b in member.borrowed_books if b.isbn == isbn), None)
            if book:
                member.return_book(book, library)
            else:
                print("You didn't borrow this book.")

        elif choice == "7":
            print("Exiting system...")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
