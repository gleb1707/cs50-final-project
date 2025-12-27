import os

# List of folders to create
folders = [
    "art_site/templates",
    "art_site/static",
    "art_site/static/css",
    "art_site/static/js"
]

# Create folders
for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print(f"Created folder: {folder}")

# Create empty files for templates and CSS/JS
files = [
    "art_site/app.py",
    "art_site/templates/layout.html",
    "art_site/templates/index.html",
    "art_site/templates/login.html",
    "art_site/templates/register.html",
    "art_site/templates/search.html",
    "art_site/templates/article.html",
    "art_site/templates/discussion.html",
    "art_site/static/css/style.css",
    "art_site/static/js/script.js"
]

for file in files:
    with open(file, "w") as f:
        pass
    print(f"Created file: {file}")

print("All folders and empty files created!")