from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq
import pandas as pd
from langchain.schema import HumanMessage, AIMessage
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END


load_dotenv()

os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

llm = ChatGroq(model = 'llama-3.1-8b-instant')

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def symptom_checker_agent(state: AgentState):
    """Analyzes symptoms and suggests a specialist."""
    user_input = state["messages"][-1].content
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
        message = (
            f"You should visit a {specialist}.\n"
            f"Dr. {doc['doctor_name']} is available at {doc['clinic_name']} ({doc['location']}).\n"
            f"Would you like to book an appointment on {doc['available_date']} at {doc['time_slot']}?"
        )
    else:
        message = f"You should visit a {specialist}. However, no available slots were found."

    return {"messages": [AIMessage(content=message)]}



def appointment_scheduler_agent(state: AgentState):
    """Books an appointment based on specialization."""
    
    doctors = pd.read_csv("doctors.csv")
    
    conversation = " ".join([msg.content for msg in state["messages"][-5:]]).lower()
    
    if "cardiologist" in conversation or "heart" in conversation or "chest" in conversation:
        specialization = "Cardiologist"
    elif "dentist" in conversation or "tooth" in conversation:
        specialization = "Dentist"
    elif "dermatologist" in conversation or "skin" in conversation:
        specialization = "Dermatologist"
    elif "neurologist" in conversation or "brain" in conversation or "headache" in conversation:
        specialization = "Neurologist"
    else:
        specialization = "General Physician"

    available = doctors[
        (doctors["available"] == True) &
        (doctors["specialization"].str.lower() == specialization.lower())
    ]

    if available.empty:
        message = f"Sorry, no {specialization} is available right now."
    else:
        doc = available.iloc[0]
        message = (
            f"Appointment confirmed with Dr. {doc['doctor_name']} ({doc['specialization']})\n"
            f"{doc['clinic_name']}, {doc['location']}\n"
            f"{doc['available_date']} | {doc['time_slot']}\n"
            f"Fee: ${doc['consultation_fee']} | Contact: {doc['contact']}"
        )

    return {"messages": [AIMessage(content=message)]}



def drug_advisor_agent(state: AgentState):
    """Suggests general drug advice (demo)."""
    message = "You should consult your doctor before taking any medication. Stay hydrated and rest well."
    return {"messages": [AIMessage(content=message)]}



def supervisor_agent(state: AgentState):
    """Decides which agent to route next."""
    user_input = state["messages"][-1].content.lower()

    if any(word in user_input for word in ["pain", "symptom", "chest", "tooth", "rash", "dizzy", "headache", "skin", "heart"]):
        next_node = "symptom_checker"
    elif any(word in user_input for word in ["yes", "book", "appointment", "schedule", "confirm"]):
        next_node = "appointment_scheduler"
    elif any(word in user_input for word in ["drug", "medicine", "pill", "medication"]):
        next_node = "drug_advisor"
    else:
        next_node = "END"

    print(f"Supervisor routed to: {next_node}")
    return next_node



graph = StateGraph(AgentState)

graph = StateGraph(AgentState)



graph.add_node("supervisor", lambda x: x)
graph.add_node("symptom_checker", symptom_checker_agent)
graph.add_node("appointment_scheduler", appointment_scheduler_agent)
graph.add_node("drug_advisor", drug_advisor_agent)

graph.set_entry_point("supervisor")

graph.add_conditional_edges(
    "supervisor",
    supervisor_agent,
    {
        "symptom_checker": "symptom_checker",
        "appointment_scheduler": "appointment_scheduler",
        "drug_advisor": "drug_advisor",
        "END": END
    }
)


app = graph.compile()

if __name__ == "__main__":
    print("=== AI Medical Assistant ===\n")
    
    messages = []
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Thank you for using AI Medical Assistant. Goodbye!")
            break
            
        messages.append(HumanMessage(content=user_input))
        
        result = app.invoke({"messages": messages})
        
        messages = result["messages"]
        
        print(f"\nAssistant: {messages[-1].content}\n")