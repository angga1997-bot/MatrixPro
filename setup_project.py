import os

BASE = os.path.dirname(os.path.abspath(__file__))

folders = [
    "views",
    "database",
    "assets",
]

for f in folders:
    os.makedirs(os.path.join(BASE, f), exist_ok=True)
    print(f"✅ Folder created: {f}/")

# Buat __init__.py agar Python mengenali sebagai package
for pkg in ["views", "database"]:
    init_path = os.path.join(BASE, pkg, "__init__.py")
    if not os.path.exists(init_path):
        open(init_path, "w").close()
        print(f"✅ Created: {pkg}/__init__.py")
    else:
        print(f"⏭  Already exists: {pkg}/__init__.py")

print("\n✅ Project structure ready!")
print("\nExpected structure:")
print("""
SKILLPRO/
├── main.py
├── setup_project.py
├── views/
│   ├── __init__.py          ← REQUIRED
│   ├── theme_manager.py
│   ├── dashboard_view.py
│   ├── register_machine_view.py
│   └── register_operator_view.py
├── database/
│   ├── __init__.py          ← REQUIRED
│   └── db_manager.py
└── assets/
""")