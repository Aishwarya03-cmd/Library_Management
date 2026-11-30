# 📚 PageTurner – Library Management REST API

PageTurner is a web-based Library Management System built using Python and FastAPI. It provides an easy-to-use dashboard to manage books, track library statistics, and handle book borrowing and returning operations.

## 🚀 Features

- **Book Management:** Add, view, update, and delete books.
- **Borrow Books:** Manage book borrowing operations.
- **Return Books:** Track returned books and update availability.
- **Dashboard:** View library statistics.
- **Category Management:** Organize books by category.
- **REST API:** Backend APIs built using FastAPI.
- **Database:** Store book information using SQLite.
- **Responsive UI:** Simple and user-friendly interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API framework |
| SQLite | Database |
| HTML | Frontend structure |
| CSS | Styling |
| JavaScript | Frontend functionality |
| Uvicorn | ASGI server |

## 📂 Project Structure

```text
Library_Management/
│
├── main.py
├── requirement.txt
├── README.md
├── .gitignore
│
├── .vscode/
│   └── launch.json
│
└── static/
    ├── index.html
    ├── style.css
    └── app.js
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Aishwarya03-cmd/Library_Management.git
```

### 2. Open the project folder

```bash
cd Library_Management
```

### 3. Install dependencies

```bash
pip install -r requirement.txt
```

### 4. Run the application

```bash
python3 -m uvicorn main:app --reload
```

### 5. Open in browser

```text
http://127.0.0.1:8000
```

## 📡 API Documentation

FastAPI provides interactive API documentation.

After starting the application, visit:

```text
http://127.0.0.1:8000/docs
```

## 🎯 Project Objective

The main objective of PageTurner is to simplify library operations through a digital platform. It helps manage book records, monitor availability, and organize borrowing and returning activities efficiently.

## 👩‍💻 Author

**Aishwarya Gudi**

GitHub: [Aishwarya03-cmd](https://github.com/Aishwarya03-cmd)

---

⭐ If you find this project useful, feel free to explore the repository!
