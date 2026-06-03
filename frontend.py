import streamlit as st
from langchain_core.messages import HumanMessage
import random
import uuid
import requests
################################## function ####################################

def generate_thread_id():
    return str(uuid.uuid4())

def reset_new_chat():
    new_thread = generate_thread_id()
    st.session_state['thread_id'] = new_thread
    st.session_state['chat_threads'].append(new_thread)
    st.session_state['message_list'] = []
    
def add_thread(thread_id):
    if thread_id and thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def delete_thread(thread_id):
    if thread_id in st.session_state['chat_threads']:
        st.session_state['chat_threads'].remove(thread_id)

    requests.delete(f"http://127.0.0.1:8000/thread/{thread_id}")
    st.session_state['message_list'] = []

    st.session_state['thread_id'] = None

def load_conversation(thread_id):

    response = requests.get(
        f"http://127.0.0.1:8000/thread/{thread_id}"
    )

    return response.json()

################################## function ####################################
if 'message_list' not in st.session_state:
    st.session_state['message_list'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    response = requests.get("http://127.0.0.1:8000/threads")
    st.session_state['chat_threads'] = (response.json()["threads"])

add_thread(st.session_state['thread_id'])


####################################### sidebar ###################################

st.sidebar.title("medical AI Chatbot")
if st.sidebar.button("New Chat"):
    reset_new_chat()

if st.sidebar.button("Delete thread"):
    delete_thread(st.session_state['thread_id'])
    
st.sidebar.title("My Conversation History")

chat_tab, condition_tab, medication_tab = st.tabs(
    [
        "💬 Chat",
        "🩺 Medical Conditions",
        "💊 Medications"
    ]
)
with condition_tab:

    st.header("Medical Conditions")

    try:

        response = requests.get(
            "http://127.0.0.1:8000/conditions"
        )

        conditions = response.json()

        if len(conditions) == 0:

            st.info(
                "No medical conditions found."
            )

        else:

            for condition in conditions:

                st.success(
                    condition[1]
                )

    except Exception as e:

        st.error(str(e))

with medication_tab:

    st.header("Medications")

    try:

        response = requests.get(
            "http://127.0.0.1:8000/medications"
        )

        medications = response.json()

        if len(medications) == 0:

            st.info(
                "No medications found."
            )

        else:

            for medication in medications:

                st.success(
                    f"{medication[1]}"
                )

    except Exception as e:

        st.error(str(e))

with chat_tab:

    if st.session_state['thread_id'] is None:
        st.info(
            "Create a new thread to start chatting"
        )

    for message in st.session_state['message_list']:

        if message['role'] == 'user':

            with st.chat_message('user'):
                st.write(message['message'])

        else:

            with st.chat_message('assistant'):
                st.write(message['message'])

    user_query = st.chat_input(
        "Type Here",
        disabled=(
            st.session_state['thread_id']
            is None
        )
    )

    if user_query:

        st.session_state['message_list'].append(
            {
                'role':'user',
                'message':user_query
            }
        )

        with st.chat_message("user"):
            st.write(user_query)

        response = requests.post(
            "http://127.0.0.1:8000/chat",
            json={
                "thread_id":
                st.session_state["thread_id"],

                "message":
                user_query
            }
        )

        ai_message = response.json()["answer"]

        with st.chat_message("assistant"):
            st.write(ai_message)

        st.session_state['message_list'].append(
            {
                'role':'ai',
                'message':ai_message
            }
        )

for thread in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(thread):
        st.session_state['thread_id'] = thread
        messages = load_conversation(thread)
        temp_list = []
        for message in messages:
            temp_list.append(
                {
                    "role":message["role"],
                    "message":message["message"]
                }
            )
        st.session_state['message_list'] = temp_list

# ####################################### sidebar ###################################
# if st.session_state['thread_id'] is None:
#     st.info("Create a new thread to start chatting")
    
# for message in st.session_state['message_list']:
#     if message['role'] == 'user':
#         with st.chat_message('user'):
#             st.text(message['message'])
#     else:
#         with st.chat_message('assistant'):
#             st.text(message['message'])

# user_query = st.chat_input(
#     'type here',
#     disabled=st.session_state['thread_id'] is None
# )

# if user_query:

#     st.session_state['message_list'].append(
#         {
#             'role':'user',
#             'message':user_query
#         }
#     )

#     with st.chat_message("user"):
#         st.write(user_query)

#     response = requests.post(
#         "http://127.0.0.1:8000/chat",
#         json={
#             "thread_id":
#             st.session_state["thread_id"],

#             "message":
#             user_query
#         }
#     )

#     ai_message = response.json()["answer"]

#     with st.chat_message("assistant"):
#         st.write(ai_message)

#     st.session_state['message_list'].append(
#         {
#             'role':'ai',
#             'message':ai_message
#         }
#     )

#     ai_message = response.json()["answer"]
#     with st.chat_message("assistant"):
#         st.write(ai_message)
#     st.session_state['message_list'].append({'role':'ai','message':ai_message})

