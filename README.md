# AI Medical Assistant

An interactive web app demo of an AI-enabled medical assistant that analyzes user-reported symptoms, recommends an appropriate specialist, and supports booking follow-up appointments. The project pairs a FastAPI backend (including a LangGraph-based orchestration workflow) with a modern React frontend styled for healthcare use.

## Features
- Symptom analysis currently powered by a rules-based FastAPI endpoint, with an LLM pipeline (`medical_assistant_2.py`) ready for upcoming integration.
- FastAPI REST endpoint (`/analyze`) that inspects symptoms, references provider availability from `doctors.csv`, and returns structured advice (`backend_api.py`).
- Responsive React UI (Vite + React) with loading states, error handling, result cards, and an appointment booking modal (`frontend/`).
- Configurable datasource of specialists and schedules via `doctors.csv` for quick experimentation.
- Notebook (`medical_assistant_2.ipynb`) capturing iterative development and analysis steps.

## Project Structure
```
AI-Medical-Assistant/
├── backend_api.py             # FastAPI service exposing /analyze
├── doctors.csv                # Sample provider directory & availability
├── medical_assistant_2.py     # LangGraph workflow wiring Groq LLM agents
├── medical_assistant_2.ipynb  # Notebook version of the assistant logic
├── requirements.txt           # Python dependencies
├── frontend/                  # React single-page app (Vite) for the UI
├── venv/                      # Optional local Python virtual environment
└── README.md
```

## Prerequisites
- **Python**: 3.9+ (tested with 3.10)
- **Node.js**: 18+ (for the Vite React frontend)
- **npm**: comes bundled with Node 18+

## 1. Backend Setup
1. (Optional) create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure secrets in an `.env` file at the project root:
   ```bash
   GROQ_API_KEY=your_groq_api_key
   OPENAI_API_KEY=optional_if_needed
   ```
   > Do **not** commit real API keys to version control. The CLI workflow (`medical_assistant_2.py`) loads these values through `python-dotenv`.

### Running the FastAPI service
```bash
uvicorn backend_api:app --reload --host 0.0.0.0 --port 8000
```
The service exposes `POST /analyze` and expects JSON like:
```json
{
  "text": "Persistent cough, mild fever, and fatigue for a few days"
}
```
Example request:
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Headache and dizziness since yesterday"}'
```

### Running the conversational CLI (optional)
Use the LangGraph workflow directly for dialogue-style testing:
```bash
python medical_assistant_2.py
```
Type symptoms or booking requests; enter `quit` to exit.

## 2. Frontend Setup
1. Install frontend dependencies (first run only):
   ```bash
   cd frontend
   npm install
   ```
2. Configure the backend endpoint in `frontend/.env` (create if absent):
   ```bash
   VITE_ASSISTANT_API=http://localhost:8000/analyze
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   The site is served on `http://localhost:5173/` by default.

> When deploying, point `VITE_ASSISTANT_API` to your hosted API. The React app reads this value via `import.meta.env.VITE_ASSISTANT_API`, falling back to `/api/assistant/analyze`.

## Data Source (`doctors.csv`)
| Column            | Description                                          |
|-------------------|------------------------------------------------------|
| `doctor_id`       | Unique identifier for the physician record           |
| `doctor_name`     | Specialist's name                                    |
| `specialization`  | Field of expertise (Cardiologist, Dentist, etc.)     |
| `clinic_name`     | Clinic or hospital name                              |
| `available`       | Boolean flag indicating active availability          |
| `location`        | City or neighborhood                                 |
| `consultation_fee`| Approximate fee (USD)                                |
| `contact`         | Phone or contact number                              |
| `available_date`  | Next available appointment date                      |
| `time_slot`       | Preferred consultation time                          |

Update this CSV to reflect real-world schedules or connect the backend to a proper database for production deployments.

## Development Notes
- The FastAPI app currently uses simple keyword heuristics to choose specialists. Swap in the LangGraph pipeline (or other ML models) for richer reasoning, and update the API to call those routines.
- CORS is enabled for all origins in `backend_api.py`; tighten this list before deploying in production.
- The React UI uses Vite and Tailwind-free custom CSS. Adjust `frontend/src/styles/App.css` for branding changes.

## Future Enhancements
- Integrate secure authentication and patient data storage.
- Add more robust symptom classification using trained models or external APIs.
- Persist appointment requests to a database or scheduling service.
- Expand automated testing (unit tests for agent routing, component tests for the frontend).

## License
This project is provided as-is for educational purposes. Add your preferred license here before distribution.
