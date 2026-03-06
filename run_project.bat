@echo off
start cmd /k "cd backend && pip install -r requirements.txt && python app.py"
start cmd /k "cd frontend && npm install --legacy-peer-deps && npm run dev"
echo ArcheoVis is starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
pause
