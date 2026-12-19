import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MAX_BOOKS = 5

SAMPLE_BOOKS = {
    "B101": ["Where the Crawdads Sing", "Delia Owens", "Mystery", 3],
    "B102": ["Dune", "Frank Herbert", "Sci-Fi", 2],
    "B103": ["The Da Vinci Code", "Dan Brown", "Thriller", 1],
    "B104": ["The Warmth of Other Suns", "Isabel Wilkerson", "History", 1],
    "B105": ["The Hunger Games", "Suzanne Collins", "Dystopian", 4],
}


class Book:
    def __init__(self, bookId, title, author, genre, copies):
        self.bookId = bookId
        self.title = title
        self.author = author
        self.genre = genre
        self.copies = copies

    def isAvailable(self):
        return self.copies > 0

    def reduceCopies(self, quantity=1):
        if self.copies >= quantity:
            self.copies -= quantity
            return True
        return False

    def getDetails(self):
        return "%-6s%-30s%-20s%-12s%d" % (
            self.bookId, self.title, self.author, self.genre, self.copies)

    def toFileRecord(self):
        return "%s|%s|%s|%s|%d" % (
            self.bookId, self.title, self.author, self.genre, self.copies)


class BookCatalog:
    def __init__(self):
        self.books = {}

    def loadBooks(self, fileName):
        self.books = {}
        with open(fileName, "r") as file:
            for lineNumber, line in enumerate(file, start=1):
                if line.strip() == "":
                    continue
                try:
                    bookId, title, author, genre, copies = line.strip().split("|")
                    self.books[bookId] = Book(bookId, title, author, genre, int(copies))
                except ValueError:
                    print("Warning: skipping malformed line", lineNumber, "in", fileName)

    def saveBooks(self, fileName):
        with open(fileName, "w") as file:
            for book in self.books.values():
                file.write(book.toFileRecord() + "\n")

    def findBook(self, bookId):
        return self.books.get(bookId.strip().upper())

    def getBooksByGenre(self, genre):
        genre = genre.strip().lower()
        return [book for book in self.books.values() if book.genre.lower() == genre]

    def getAvailableBooks(self):
        return [book for book in self.books.values() if book.isAvailable()]


class CheckoutItem:
    def __init__(self, book, quantity):
        self.book = book
        self.quantity = quantity

    def getBookId(self):
        return self.book.bookId

    def getItemSummary(self):
        return "%s by %s (Quantity: %d)" % (self.book.title, self.book.author, self.quantity)


class CheckoutCart:
    def __init__(self):
        self.checkoutItems = []

    def addBook(self, book, quantity=1):
        """Add a book to the cart. Returns True on success, False otherwise."""
        if not book.isAvailable():
            print("Error: Book is not available.")
        elif self.containsBook(book.bookId):
            print("Error: Book is already in checkout.")
        elif quantity < 1:
            print("Error: Quantity must be at least 1.")
        elif self.getBookCount() + quantity > MAX_BOOKS:
            print("Error: Maximum checkout limit is %d books." % MAX_BOOKS)
        elif quantity > book.copies:
            print("Error: Not enough copies available.")
        else:
            self.checkoutItems.append(CheckoutItem(book, quantity))
            print("Book successfully added!")
            return True
        return False

    def removeBook(self, bookId):
        for item in self.checkoutItems:
            if item.getBookId() == bookId:
                self.checkoutItems.remove(item)
                print("Book successfully removed.")
                return True

        print("Error: Book is not in checkout.")
        return False

    def clearCart(self):
        self.checkoutItems.clear()
        print("Checkout cleared.")

    def getBookCount(self):
        return sum(item.quantity for item in self.checkoutItems)

    def containsBook(self, bookId):
        return any(item.getBookId() == bookId for item in self.checkoutItems)

    def getCheckoutSummary(self):
        if len(self.checkoutItems) == 0:
            return "Your checkout is empty."

        summary = "CHECKOUT SUMMARY\n"
        summary += "--------------------------\n"

        for item in self.checkoutItems:
            summary += "Book ID: " + item.getBookId() + "\n"
            summary += item.getItemSummary() + "\n"
            summary += "--------------------------\n"

        summary += "Total books: " + str(self.getBookCount())

        return summary


class CheckoutValidator:
    def validateCheckout(self, cart):
        if cart.getBookCount() == 0 or cart.getBookCount() > MAX_BOOKS:
            return False

        for item in cart.checkoutItems:
            if item.quantity > item.book.copies:
                return False

        return True


class LibraryMember:
    def __init__(self, memberID, firstName, lastName):
        self.memberID = memberID
        self.firstName = firstName
        self.lastName = lastName

    def getMemberDetails(self):
        return {
            "Member ID": self.memberID,
            "First Name": self.firstName,
            "Last Name": self.lastName,
        }


class Checkout:
    def __init__(self, checkoutId, libraryMember, checkoutCart, checkoutValidator,
                 loanDays=14, status="Pending"):
        self.checkoutId = checkoutId
        self.libraryMember = libraryMember
        self.checkoutCart = checkoutCart
        self.checkoutValidator = checkoutValidator
        self.loanDays = loanDays
        self.status = status

    def completeCheckout(self):
        if not self.checkoutValidator.validateCheckout(self.checkoutCart):
            return False

        for item in self.checkoutCart.checkoutItems:
            item.book.reduceCopies(item.quantity)

        self.status = "Completed"
        return True

    def generateConfirmation(self):
        confirmation = "CHECKOUT CONFIRMATION\n"
        confirmation += "--------------------------\n"
        confirmation += "Checkout ID: " + self.checkoutId + "\n"
        confirmation += str(self.libraryMember.getMemberDetails()) + "\n"
        confirmation += self.checkoutCart.getCheckoutSummary() + "\n"
        confirmation += "Loan Period: " + str(self.loanDays) + " days\n"
        confirmation += "Checkout Status: " + self.status

        return confirmation

    def toFileRecord(self):
        bookIds = []

        for item in self.checkoutCart.checkoutItems:
            bookIds.append(item.getBookId() + ":" + str(item.quantity))

        memberName = self.libraryMember.firstName + " " + self.libraryMember.lastName

        return "%s|%s|%s|%s|%d|%s" % (
            self.checkoutId,
            memberName,
            self.libraryMember.memberID,
            ",".join(bookIds),
            self.loanDays,
            self.status,
        )


class CheckoutHistory:
    def __init__(self, fileName=os.path.join(BASE_DIR, "checkouts.txt")):
        self.fileName = fileName

    def saveCheckout(self, checkout):
        if checkout.status != "Completed":
            print("Error: only completed checkouts can be saved.")
            return False

        try:
            with open(self.fileName, "a") as file:
                file.write(checkout.toFileRecord() + "\n")
        except OSError:
            print("Error: could not write to", self.fileName)
            return False
        return True

    def getCheckoutHistory(self):
        history = []

        try:
            with open(self.fileName, "r") as file:
                for line in file:
                    if line.strip() == "":
                        continue

                    try:
                        checkoutId, memberName, memberId, bookIds, loanDays, status = \
                            line.strip().split("|")
                        history.append({
                            "checkoutId": checkoutId,
                            "memberName": memberName,
                            "memberId": memberId,
                            "bookIds": bookIds.split(","),
                            "loanDays": int(loanDays),
                            "status": status,
                        })
                    except ValueError:
                        print("Warning: skipping malformed history record.")

        except FileNotFoundError:
            pass

        return history

    def getNextCheckoutId(self):
        return "C%03d" % (len(self.getCheckoutHistory()) + 1)


# ---------- Input helpers ----------

def promptRequired(prompt):
    """Ask until the user enters something non-empty that contains no '|'."""
    while True:
        value = input(prompt).strip()
        if value == "":
            print("Error: this field cannot be blank.")
        elif "|" in value:
            print("Error: the '|' character is not allowed.")
        else:
            return value


def promptBook(catalog, cart):
    while True:
        book = catalog.findBook(input("Enter book ID: "))

        if book is None or not book.isAvailable():
            print("Error: that ID does not match an available book.")
        elif cart.containsBook(book.bookId):
            print("Error: that book is already in your checkout.")
        else:
            return book


def promptQuantity(book, cart):
    maxAllowed = min(book.copies, MAX_BOOKS - cart.getBookCount())

    while True:
        quantity = input("Enter quantity (1-%d): " % maxAllowed).strip()

        if not quantity.isdigit():
            print("Error: enter a whole number.")
            continue

        quantity = int(quantity)

        if quantity < 1:
            print("Error: quantity must be at least 1.")
        elif quantity > maxAllowed:
            print("Error: you can take at most", maxAllowed, "of this book.")
        else:
            return quantity


def printBookList(books):
    print("Available Books: ")
    print("_" * 80)
    print("%-6s%-30s%-20s%-12s%s" % ("ID", "Title", "Author", "Genre", "Copies"))

    for book in books:
        print(book.getDetails())


# ---------- Main program ----------

def main():
    fileName = os.path.join(BASE_DIR, "books.txt")
    catalog = BookCatalog()

    try:
        catalog.loadBooks(fileName)
    except FileNotFoundError:
        for bookId, info in SAMPLE_BOOKS.items():
            catalog.books[bookId] = Book(bookId, *info)
        catalog.saveBooks(fileName)

    if not catalog.getAvailableBooks():
        print("Sorry, no books are available.")
        return

    cart = CheckoutCart()

    while True:
        choices = [b for b in catalog.getAvailableBooks()
                   if not cart.containsBook(b.bookId)]

        if not choices:
            print("No more books are available to add.")
            break

        printBookList(choices)

        book = promptBook(catalog, cart)
        print("You selected:", book.title)

        quantity = promptQuantity(book, cart)
        cart.addBook(book, quantity)

        if cart.getBookCount() >= MAX_BOOKS:
            print("You have reached the limit of %d books." % MAX_BOOKS)
            break

        if input("Add another book? (y/n): ").strip().lower() != "y":
            break

    if cart.getBookCount() == 0:
        print("Your checkout is empty. Goodbye!")
        return

    print()
    memberID = promptRequired("Enter your Member ID: ")
    firstName = promptRequired("Enter your first name: ")
    lastName = promptRequired("Enter your last name: ")

    member = LibraryMember(memberID, firstName, lastName)
    validator = CheckoutValidator()
    history = CheckoutHistory()

    checkout = Checkout(history.getNextCheckoutId(), member, cart, validator)

    if checkout.completeCheckout() and history.saveCheckout(checkout):
        catalog.saveBooks(fileName)

        print()
        print(checkout.generateConfirmation())

        print("\nUpdated Book Inventory:")
        for item in cart.checkoutItems:
            print(item.book.getDetails())
    else:
        print("Checkout could not be completed.")


if __name__ == "__main__":
    main()