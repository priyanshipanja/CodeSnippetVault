# Code Snippet Vault 

A centralized, responsive web platform for developers to organize, search, and manage reusable code snippets across multiple programming languages.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-000000?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- **Store Code Snippets:** Easily add, archive, and maintain reusable code snippets in one centralized vault.
- **Validate Mandatory Fields:** Built-in validation checks on required fields to prevent incomplete submissions.
- **Display Validation Messages:** Clear, real-time alert messages guiding users through form corrections.
- **Programming Language Categorization:** Clean categorization supporting Python, JavaScript, C++, HTML/CSS, and more.
- **Tag-Based Organization:** Add and filter custom tags to organize snippets by libraries, topics, or projects.
- **Search Capabilities:**
  - **Search by Keyword:** Fast querying across snippet titles and descriptions.
  - **Search by Programming Language:** Instantly filter snippets specific to any language.
  - **Search by Tags:** Pull all snippets associated with specific tags.
- **View Snippet Details:** Dedicated snippet detail view for quick inspection, metadata review, and syntax review.
- **Copy / Re-use Code Snippets:** Easy workflow to copy and re-use code directly into your development environment.
- **Edit & Delete Snippets:** Full control to update or delete code snippets anytime.
- **User Authentication:** Secure registration and login flow utilizing hashed credentials (`Werkzeug`).
- **Personalized Dashboard:** Clean overview displaying snippet metrics, recent additions, and categorized collections.
- **Responsive Interface:** Modern developer-centric UI with custom styling and sidebar navigation.

---

## Project Structure

```
CodeSnippetVault/
├── Templates/
│   ├── index.html            # Landing / Dashboard view
│   ├── login.html            # User login
│   ├── register.html         # User registration
│   ├── add_snippet.html      # Create new snippet form
│   ├── edit_snippet.html     # Modify existing snippet
│   ├── view_snippet.html     # Snippet details & copy view
│   ├── all_snippets.html     # Full snippet library
│   ├── search.html           # Search results view
│   ├── languages.html        # Language-based browser
│   ├── tags.html             # Tag directory
│   ├── settings.html         # User settings
│   └── sidebar.html          # Reusable navigation sidebar
├── static/
│   └── style.css             # Application styling & layout
├── app.py                    # Flask application, routing & DB handling
├── requirements.txt          # Python dependencies
└── README.md
```

---

## Tech Stack

- **Backend:** Python (Flask)
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Jinja2 Templates
- **Security:** Werkzeug password hashing & session management

---

## Getting Started

### Prerequisites

- Python 3.8+ installed on your system
- `pip` package manager

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/priyanshipanja/CodeSnippetVault.git
   cd CodeSnippetVault
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Open in browser:**
   Navigate to `http://127.0.0.1:5000/`

---

## Author

**Priyanshi Panja**
- GitHub: [@priyanshipanja](https://github.com/priyanshipanja)

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
