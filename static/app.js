
const API = "/api";

const $ = id => document.getElementById(id);

async function api(path, options = {}) {
    const response = await fetch(API + path, {
        headers: {"Content-Type": "application/json"},
        ...options
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
    }

    return data;
}

async function loadStats() {
    const s = await api("/stats");

    $("titles").textContent = s.titles;
    $("copies").textContent = s.copies;
    $("available").textContent = s.available;
    $("borrowed").textContent = s.borrowed;
}

async function loadCategories() {
    const categories = await api("/categories");
    const select = $("category");
    const current = select.value;

    select.innerHTML =
        '<option value="All">All Categories</option>';

    categories.forEach(category => {
        const option = document.createElement("option");
        option.value = category;
        option.textContent = category;
        select.appendChild(option);
    });

    select.value = categories.includes(current) ? current : "All";
}

async function loadBooks() {
    const params = new URLSearchParams({
        search: $("search").value,
        category: $("category").value
    });

    const books = await api("/books?" + params.toString());

    $("count").textContent = books.length;

    const rows = $("bookRows");
    rows.innerHTML = "";

    if (!books.length) {
        rows.innerHTML =
            '<tr><td colspan="5">No books found.</td></tr>';
        return;
    }

    books.forEach(book => {
        const tr = document.createElement("tr");

        const details = document.createElement("td");
        details.textContent = book.title + " — " + book.author;

        const category = document.createElement("td");
        category.textContent = book.category;

        const isbn = document.createElement("td");
        isbn.textContent = book.isbn || "—";

        const availability = document.createElement("td");
        availability.textContent =
            `${book.available_copies} / ${book.total_copies}`;

        const actions = document.createElement("td");

        function addAction(label, callback, disabled = false) {
            const button = document.createElement("button");
            button.className = "action";
            button.textContent = label;
            button.disabled = disabled;
            button.addEventListener("click", callback);
            actions.appendChild(button);
        }

        addAction("Borrow", () => borrowBook(book.id),
            book.available_copies === 0);

        addAction("Return", () => returnBook(book.id),
            book.available_copies === book.total_copies);

        addAction("Edit", () => editBook(book));

        addAction("Delete", () => deleteBook(book.id));

        tr.append(details, category, isbn, availability, actions);
        rows.appendChild(tr);
    });
}

async function loadAll() {
    try {
        await loadStats();
        await loadCategories();
        await loadBooks();
    } catch (error) {
        alert(error.message);
    }
}

function openForm(book = null) {
    $("bookForm").reset();
    $("error").textContent = "";

    $("bookId").value = book ? book.id : "";
    $("formTitle").textContent =
        book ? "Update Book" : "Add a New Book";

    $("title").value = book ? book.title : "";
    $("author").value = book ? book.author : "";
    $("bookCategory").value = book ? book.category : "";
    $("isbn").value = book ? book.isbn || "" : "";
    $("totalCopies").value = book ? book.total_copies : 1;

    $("bookModal").classList.add("show");
}

function closeForm() {
    $("bookModal").classList.remove("show");
}

async function editBook(book) {
    openForm(book);
}

async function borrowBook(id) {
    try {
        await api(`/books/${id}/borrow`, {method: "POST"});
        await loadAll();
    } catch (error) {
        alert(error.message);
    }
}

async function returnBook(id) {
    try {
        await api(`/books/${id}/return`, {method: "POST"});
        await loadAll();
    } catch (error) {
        alert(error.message);
    }
}

async function deleteBook(id) {
    if (!confirm("Delete this book?")) return;

    try {
        await api(`/books/${id}`, {method: "DELETE"});
        await loadAll();
    } catch (error) {
        alert(error.message);
    }
}

$("bookForm").addEventListener("submit", async event => {
    event.preventDefault();

    const id = $("bookId").value;

    const book = {
        title: $("title").value.trim(),
        author: $("author").value.trim(),
        category: $("bookCategory").value.trim(),
        isbn: $("isbn").value.trim() || null,
        total_copies: Number($("totalCopies").value)
    };

    try {
        await api(id ? `/books/${id}` : "/books", {
            method: id ? "PUT" : "POST",
            body: JSON.stringify(book)
        });

        closeForm();
        await loadAll();

    } catch (error) {
        $("error").textContent = error.message;
    }
});

$("date").textContent =
    new Date().toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });

loadAll();
