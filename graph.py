# state.py
import sqlite3
import json
from database import medical_conn,medical_cursor
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START ,END
from langgraph.graph.message import add_messages
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel

class ClassState(TypedDict):

    messages: Annotated[list[BaseMessage],add_messages]
    medical_context:str

load_dotenv()

model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.5
)

def extract_medical_memory(state:ClassState):

    latest_message = state["messages"][-1].content

    prompt = f"""
        Extract medical information.

        Return JSON only.

        Format:

        {{
            "conditions":[],
            "medications":[]
        }}

        Text:
        {latest_message}
        """
    print("EXTRACT NODE CALLED")
    print("USER MESSAGE:", latest_message)
    response = model.invoke(prompt)

    print(response.content)
    clean_response = (
        response.content
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    try:

        extracted = json.loads(clean_response)

        conditions = extracted.get(
            "conditions",
            []
        )

        medications = extracted.get(
            "medications",
            []
        )
        print(conditions)
        print(medications)
        for condition in conditions:

            medical_cursor.execute(
                """
                INSERT OR IGNORE INTO
                medical_conditions(
                    condition_name
                )
                VALUES(?)
                """,
                (condition,)
            )

        for medication in medications:

            medical_cursor.execute(
                """
                INSERT INTO medications(
                    medication_name,
                    dosage
                )
                VALUES(?,?)
                """,
                (
                    medication,
                    ""
                )
            )
        print("data saved")
        medical_conn.commit()

    except:

        pass

    return {}

def load_medical_memory(state:ClassState):

    medical_cursor.execute(
        """
        SELECT condition_name
        FROM medical_conditions
        """
    )

    conditions = medical_cursor.fetchall()

    medical_cursor.execute(
        """
        SELECT medication_name
        FROM medications
        """
    )

    medications = medical_cursor.fetchall()

    condition_text = "\n".join(
        c[0]
        for c in conditions
    )

    medication_text = "\n".join(
        m[0]
        for m in medications
    )

    medical_context = f"""
        Known Conditions:

        {condition_text}

        Known Medications:

        {medication_text}
        """

    return {
        "medical_context":
        medical_context
    }

def chat_node(state):

    latest_message = (
        state["messages"][-1].content
    )

    prompt = f"""
        You are a medical AI assistant.

        Patient Information:

        {state["medical_context"]}

        Question:

        {latest_message}

        Use patient information
        when answering.
        """

    response = model.invoke(prompt)

    return {
        "messages":[response]
    }

checkpoint_conn = sqlite3.connect("chat_history.db",check_same_thread=False)

checkpointer = SqliteSaver(checkpoint_conn)

graph = StateGraph(ClassState)
graph.add_node("extract_medical_memory",extract_medical_memory)
graph.add_node("load_medical_memory",load_medical_memory)
graph.add_node("chat_node", chat_node)

graph.add_edge(START,"extract_medical_memory")
graph.add_edge("extract_medical_memory","load_medical_memory")
graph.add_edge("load_medical_memory","chat_node")
graph.add_edge("chat_node",END)

chatbot = graph.compile(checkpointer=checkpointer)

def generate_old_thread_id():

    all_threads = set()

    for check in checkpointer.list(None):

        all_threads.add(
            check.config["configurable"]["thread_id"]
        )

    return list(all_threads)


def delete_thread_from_db(thread_id):

    cursor = checkpoint_conn.cursor()

    cursor.execute(
        """
        DELETE FROM checkpoints
        WHERE thread_id = ?
        """,
        (thread_id,)
    )

    checkpoint_conn.commit()