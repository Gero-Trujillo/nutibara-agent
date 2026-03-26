import time

# A simple dictionary to hold session data:
# {
#    "sender_number": {
#        "last_interaction": 1699999999.0,
#        "chat_history": ["user: Hi", "ai: Hello..."],
#        "logged_in_employee": None, # o dict con datos del empleado
#        "role": None
#    }
# }

SESSION_TIMEOUT_SECONDS = 1800  # 30 minutos de inactividad
sessions = {}

def get_session(sender_number: str) -> dict:
    now = time.time()
    session = sessions.get(sender_number)
    
    # Check if session exists and is active
    if session:
        if (now - session["last_interaction"]) > SESSION_TIMEOUT_SECONDS:
            # Session expired, reset it
            session = {
                "last_interaction": now,
                "chat_history": [],
                "logged_in_employee": None,
                "role": None
            }
            sessions[sender_number] = session
        else:
            # Update last interaction
            session["last_interaction"] = now
    else:
        # Create new session
        session = {
            "last_interaction": now,
            "chat_history": [],
            "logged_in_employee": None,
            "role": None
        }
        sessions[sender_number] = session
        
    return session

def update_session_history(sender_number: str, user_message: str, ai_response: str):
    session = get_session(sender_number)
    session["chat_history"].append(f"Usuario: {user_message}")
    session["chat_history"].append(f"AI: {ai_response}")
    # Mantener solo los últimos 10 mensajes para no saturar el prompt con demasiado contexto
    if len(session["chat_history"]) > 20: 
        session["chat_history"] = session["chat_history"][-20:]

def login_employee(sender_number: str, employee_data: dict):
    session = get_session(sender_number)
    session["logged_in_employee"] = employee_data
    session["role"] = employee_data.get("role", "Empleado Regular")

def logout_employee(sender_number: str):
    session = get_session(sender_number)
    session["logged_in_employee"] = None
    session["role"] = None
    session["chat_history"] = [] # Opcional: limpiar la historia al hacer logout
