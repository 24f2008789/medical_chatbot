from fastapi import FastAPI
from database import medical_conn, medical_cursor
from pydantic import BaseModel
from graph import chatbot
from langchain_core.messages import HumanMessage
from graph import generate_old_thread_id,delete_thread_from_db

app = FastAPI()

class ConditionRequest(BaseModel):
    condition_name:str


class MedicationRequest(BaseModel):
    medication_name:str
    dosage:str

class ChatRequest(BaseModel):
    thread_id:str
    message:str

@app.get("/")
def home():
    return {
        "message": "Medical AI Backend Running"
    }

@app.post("/chat")
def chat(data: ChatRequest):
    
    print("MESSAGE RECEIVED :", data.message)
    response = chatbot.invoke(
        {
            "messages": [
                HumanMessage(
                    content=data.message
                )
            ]
        },
        config={
            "configurable": {
                "thread_id": data.thread_id
            }
        }
    )

    return {
        "answer":
        response["messages"][-1].content
    }


@app.post("/condition")
def add_condition(data:ConditionRequest):

    medical_cursor.execute(
        """
        INSERT OR IGNORE INTO medical_conditions(
            condition_name
        )
        VALUES(?)
        """,
        (data.condition_name,)
    )

    medical_conn.commit()

    return {
        "message":"Condition Added Successfully"
    }

@app.get("/threads")
def get_threads():

    return {
        "threads":
        generate_old_thread_id()
    }

@app.delete("/thread/{thread_id}")
def delete_thread(thread_id:str):

    delete_thread_from_db(
        thread_id
    )

    return {
        "message":"deleted"
    }


@app.get("/thread/{thread_id}")
def load_thread(thread_id:str):

    state = chatbot.get_state(
        config={
            "configurable":{
                "thread_id":thread_id
            }
        }
    )

    if state.values:

        messages = []

        for msg in state.values["messages"]:

            role = (
                "user"
                if msg.type=="human"
                else "assistant"
            )

            messages.append(
                {
                    "role":role,
                    "message":msg.content
                }
            )

        return messages

    return []


@app.post("/medication")
def add_medication(
    data:MedicationRequest
):

    medical_cursor.execute(
        """
        INSERT INTO medications(
            medication_name,
            dosage
        )
        VALUES(?,?)
        """,
        (
            data.medication_name,
            data.dosage
        )
    )

    medical_conn.commit()

    return {
        "message":"Medication Added"
    }

@app.get("/conditions")
def get_conditions():

    medical_cursor.execute(
        """
        SELECT *
        FROM medical_conditions
        """
    )

    rows = medical_cursor.fetchall()

    return rows

@app.get("/medications")
def get_medications():

    medical_cursor.execute(
        """
        SELECT *
        FROM medications
        """
    )

    rows = medical_cursor.fetchall()

    return rows