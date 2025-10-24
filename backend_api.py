from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Enable CORS so your React frontend can call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or restrict to ["http://localhost:5173"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SymptomRequest(BaseModel):
    text: str


@app.post("/analyze")
def analyze_symptoms_api(request: SymptomRequest):
    user_input = request.text

    try:
        doctors = pd.read_csv("doctors.csv")

        if any(word in user_input.lower() for word in ["tooth", "gum", "mouth"]):
            specialist = "Dentist"
        elif any(word in user_input.lower() for word in ["heart", "chest"]):
            specialist = "Cardiologist"
        elif any(word in user_input.lower() for word in ["skin", "rash"]):
            specialist = "Dermatologist"
        elif any(word in user_input.lower() for word in ["headache", "dizzy", "brain"]):
            specialist = "Neurologist"
        else:
            specialist = "General Physician"

        available_doc = doctors[
            (doctors["specialization"].str.lower() == specialist.lower()) &
            (doctors["available"] == True)
        ]

        if not available_doc.empty:
            doc = available_doc.iloc[0]
            return {
                "specialist": specialist,
                "diagnosis": f"Likely requires consultation with a {specialist}.",
                "advice": f"Dr. {doc['doctor_name']} is available at {doc['clinic_name']} ({doc['location']}).",
            }
        else:
            return {
                "specialist": specialist,
                "diagnosis": f"Symptoms suggest a {specialist} visit.",
                "advice": "No available slots found currently.",
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

