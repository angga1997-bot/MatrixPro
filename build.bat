@echo off
echo Building executable...
call venv\Scripts\activate
pip install pyinstaller

echo Running PyInstaller...
pyinstaller --noconfirm --onedir --windowed ^
  --splash "MatrixPro-3.png" ^
  --add-data "MatrixPro-2.png;." ^
  --add-data "MatrixPro-1.png;." ^
  --icon "MatrixPro-2.png" ^
  --name "SkillMatrixPro" ^
  main.py

echo Done! Build can be found in the "dist" folder.
