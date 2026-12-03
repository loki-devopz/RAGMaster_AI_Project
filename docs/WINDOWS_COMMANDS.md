# Windows PowerShell command reference

```powershell
# Check installations
py --version
node --version
npm --version
git --version
psql --version

# Create and activate backend environment
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

# Start backend
python -m uvicorn app.main:app --reload --port 8000

# In another terminal, start frontend
cd frontend
npm install
npm run dev
```
