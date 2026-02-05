# 📋 Kanban TUI

<p align="center">
  <img src="assets/social-preview.png" alt="Kanban TUI Social Preview" width="100%">
</p>

[![CI](https://github.com/yourusername/kanban-tui/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/kanban-tui/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)

> **Elevate your productivity without ever leaving the terminal.** A sleek, high-performance Kanban board designed for power users who live in the shell.

---

## 📺 Demo

<p align="center">
  <img src="assets/demo.gif" alt="Kanban TUI Demo">
</p>

*   **⚡ Blazing Fast**: Built with Python and [Textual](https://textual.textualize.io/) for a smooth, reactive TUI experience.
*   **⌨️ Vim-Style Navigation**: Navigate your board with classic `h/j/k/l` keys.
*   **🔍 Power Search**: Real-time filtering with support for `#tags`.
*   **💾 Local First**: SQLite-backed persistence—your data stays on your machine.
*   **🎨 Premium Aesthetics**: Modern design with vibrant colors, tall borders, and deep styling.
*   **🛠️ Professional Tooling**: Full CI/CD suite, Ruff linting, and automated testing included.

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/kanban-tui.git
cd kanban-tui

# Create and activate environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Unix:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch the Application

```bash
python src/app.py
```

---

## ⌨️ Controller Bindings

| Key | Action |
| :--- | :--- |
| `h` / `l` | **Move** between columns (Todo, Doing, Done) |
| `j` / `k` | **Navigate** through tasks in a column |
| `n` | **New** Create a new task |
| `e` / `Enter` | **Edit** modify the selected task |
| `d` / `Del` | **Delete** remove the selected task |
| `>` / `<` | **Rotate** move a task to the next/prev status |
| `f` / `/` | **Focus Search** filter by title, description, or #tags |
| `Tab` | **Cycle** through columns |
| `?` | **Help** open the shortcut overlay |
| `q` | **Quit** exit the application |

---

## 🛠️ Development & Quality

This project is built to professional standards. To ensure code quality before pushing:

```bash
# Run linting (Ruff)
ruff check .

# Run tests (Pytest)
pytest

# Install pre-commit hooks
pre-commit install
```

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) and our [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for details.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<p align="center">
  Built with ❤️ for the Terminal Community
</p>
