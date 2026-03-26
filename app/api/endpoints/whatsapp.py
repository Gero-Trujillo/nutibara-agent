from fastapi import APIRouter, Request, Response, BackgroundTasks, HTTPException
from app.core.config import settings
from app.services.ai_agent import query_database_via_ia
from app.services.whatsapp import send_whatsapp_message
from app.services.session_manager import get_session, update_session_history, login_employee, logout_employee
from app.db.session import SessionLocal
from app.models.domain import Employee, User

router = APIRouter()

@router.get("/webhook")
def verify_webhook(request: Request):
    """
    Endpoint para que Meta (Facebook) verifique tu Webhook por primera vez.
    """
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == settings.WHATSAPP_VERIFY_TOKEN:
            return Response(content=challenge, media_type="text/plain")
        raise HTTPException(status_code=403, detail="Token de verificación inválido")
    raise HTTPException(status_code=400, detail="Faltan parámetros de verificación")

def analyze_user_identity(sender_number: str, message: str) -> str:
    """
    Verifica en la BD quién es la persona que se comunicó (Empleado, Usuario Registrado o Nuevo).
    Maneja el inicio y cierre de sesión de empleados.
    Retorna un texto/prompt adicional que le pasaremos a la IA para darle contexto.
    """
    session = get_session(sender_number)
    
    # Manejo de logout manual
    if message.lower() == "/logout":
        logout_employee(sender_number)
        return "\n\n[CONTEXTO DEL SISTEMA: El empleado acaba de cerrar sesión exitosamente. Despídete.]"
        
    db = SessionLocal()
    try:
        # Si ya está logueado, mantenemos su contexto de sesión activa
        if session.get("logged_in_employee"):
            role = session.get('role', 'Empleado')
            name = session['logged_in_employee'].get('name', 'Usuario')
            
            # Agregamos algo de historial para que mantenga el hilo
            historial_reducido = "\\n".join(session["chat_history"][-6:]) # ultimos 6 msjs (3 interchanges)
            
            return f"\n\n[CONTEXTO DEL SISTEMA: El usuario actual es un EMPLEADO en SESIÓN ACTIVA. Su nombre es {name} y su rol es {role}. Historial de conversación reciente:\\n{historial_reducido}\\nResponde de manera ejecutiva y profesional a la petición.]"
        
        # 1. Buscamos en Empleados usando sufijo
        employee = db.query(Employee).filter(Employee.phone_number.like(f"%{sender_number[-10:]}")).first()
        if employee:
            # Si el empleado entra un password exacto o "login <pass>" (depende de cómo configures)
            if str(employee.password) in message or message.lower().startswith("login "):
                # Iniciamos sesión!
                employee_data = {
                    "name": employee.name,
                    "lastname": employee.lastname,
                    "role": employee.role
                }
                login_employee(sender_number, employee_data)
                return f"\n\n[CONTEXTO DEL SISTEMA: El empleado {employee.name} acaba de INICIAR SESIÓN exitosamente con rol '{employee.role}'. Salúdalo cordialmente confirmando su login.]"
            else:
                return f"\n\n[CONTEXTO DEL SISTEMA: El usuario que te escribe es UN EMPLEADO registrado con el nombre {employee.name} {employee.lastname}. Actualmente tiene la SESIÓN CERRADA. Salúdalo y pídele OBLIGATORIAMENTE su contraseña o dile que escriba 'login <password>' para poder iniciar sesión.]"
        
        # 2. Si no es empleado, buscamos en Clientes regulares (users)
        user = db.query(User).filter(User.phone_number.like(f"%{sender_number[-10:]}")).first()
        if user:
            historial_reducido = "\\n".join(session["chat_history"][-6:])
            return f"\n\n[CONTEXTO DEL SISTEMA: CLIENTE FRECUENTE llamado {user.name} {user.lastname}. Ya lo conoces. Historial de conversación reciente:\\n{historial_reducido}\\nRespóndele de manera amigable.]"
        
        # 3. Si no es ni empleado ni usuario registrado (Nuevo)
        historial_reducido = "\\n".join(session["chat_history"][-6:])
        return f"\n\n[CONTEXTO DEL SISTEMA: CLIENTE NUEVO. Número {sender_number}. Nunca te ha hablado. Historial de conversación reciente:\\n{historial_reducido}\\nPreséntate como asistente, pide su nombre. SI EL USUARIO DA SU NOMBRE, EJECUTA EL COMANDO INSERT INTO users (name, phone_number) CON LA HERRAMIENTA SQL obligatoriamente.]"
        
    finally:
        db.close()

def process_whatsapp_message(message_data: dict):
    """
    Función que procesa el JSON de WhatsApp en segundo plano.
    Extrae el texto, se lo pasa a HEAVN11 y responde al usuario.
    """
    try:
        # Navegar el JSON de Meta
        entry = message_data.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        
        # Verificar si hay un mensaje nuevo entrante
        if "messages" in value:
            msg = value["messages"][0]
            sender_number = msg["from"] # El número de celular del cliente (ej. 573001234567)
            
            # Solo responder si es un mensaje de texto
            if msg["type"] == "text":
                text_body = msg["text"]["body"]
                
                # 0. Verificamos la identidad de la persona, pasamos el txt por si hay login
                contexto_identidad = analyze_user_identity(sender_number, text_body)
                
                # Armamos el prompt enriquecido para LangChain
                prompt_enriquecido = f"Mensaje del usuario actual: '{text_body}'. {contexto_identidad}"
                
                # 1. Pasamos el mensaje del cliente a LangChain (tu IA) con su contexto
                ai_response = query_database_via_ia(prompt_enriquecido)
                
                # Guardamos en la memoria de la sesión
                update_session_history(sender_number, text_body, ai_response)
                
                # 2. Enviamos la respuesta de la IA de vuelta a WhatsApp
                send_whatsapp_message(sender_number, ai_response)
                
    except Exception as e:
        print(f"Error procesando el mensaje de WhatsApp: {e}")

@router.post("/webhook")
async def receive_whatsapp_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Endpoint donde Meta envía cada mensaje que le entra a tu bot de WhatsApp.
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Formato JSON inválido")
    
    # Validar que efectivamente viene del tipo correcto de WhatsApp
    if body.get("object") == "whatsapp_business_account":
        # ¡Importante! Pasamos el análisis a una tarea de fondo (BackgroundTasks).
        # WhatsApp exige que le respondas HTTPS 200 OK inmediatamente (en menos de 3 seg),
        # si la IA tarda 5 segundos en procesar, WhatsApp creerá que hay error.
        background_tasks.add_task(process_whatsapp_message, body)
        return {"status": "ok"}
    
    raise HTTPException(status_code=404, detail="Evento no reconocido")