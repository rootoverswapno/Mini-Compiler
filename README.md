# Mini Compiler Visualizer (Django)

An educational web application to visualize the internal phases of a compiler for a small C-like programming language.

## Features
- **Lexical Analysis**: Tokenizes source code with type, value, line, and column info.
- **Syntax Analysis**: Builds an Abstract Syntax Tree (AST) using a manual recursive descent parser.
- **Semantic Analysis**: Manages a symbol table and checks for undeclared variables or duplicate declarations.
- **Intermediate Code Generation**: Produces Three Address Code (TAC) with temporary variables and labels.
- **Code Optimization**: Implements basic constant folding and constant propagation.
- **Target Code Generation**: Generates pseudo-assembly instructions (LOAD, STORE, ADD, etc.).
- **Interactive UI**: Real-time visualization of each phase with status indicators and detailed tables/code blocks.

## Compiler Language Support
- Variable declarations: `int x;`, `float y;`
- Assignments: `x = 10;`
- Arithmetic: `+`, `-`, `*`, `/`
- Relational: `<`, `>`, `<=`, `>=`, `==`, `!=`
- Control Flow: `if-else` statements and `while` loops.
- Output: `print(expression);`
- Comments: `// Single line comment`

## Technologies Used
- **Backend**: Python, Django 5.0
- **Frontend**: Vanilla HTML5, CSS3 (Modern Flexbox/Grid), JavaScript (Fetch API)
- **Compiler Design**: Manual Implementation (No external parser generators)

## Installation Guide

### 1. Prerequisites
- Python 3.10 or higher installed.

### 2. Create Virtual Environment
**For Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**For Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*If requirements.txt is missing, just run:* `pip install django`

### 4. Run Migrations
```bash
python manage.py migrate
```

### 5. Start Development Server
```bash
python manage.py runserver
```

### 6. Access the Application
Open your browser and go to: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## Folder Structure
- `compiler_app/`: Main Django app logic.
  - `compiler/`: Core compiler modules (lexer, parser, etc.).
  - `templates/`: HTML files.
  - `static/`: CSS and JS files.
- `compiler_visualizer_django/`: Django project settings.
- `examples/`: Sample programs for testing.

## Example Input
```c
int i;
i = 0;
while (i < 5) {
    print(i + 1);
    i = i + 1;
}
```

## Troubleshooting
- **Django command not found**: Use `python -m django <command>`.
- **CSS/JS not loading**: Ensure `DEBUG = True` in `settings.py`.

## Future Improvements
- Multi-line comments support.
- Function declarations and calls.
- More advanced optimizations (dead code elimination).
- Drag-and-drop file upload for source code.
