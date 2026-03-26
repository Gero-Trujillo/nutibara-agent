from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
from app.db.database import get_db_connection
from app.core.config import settings

def get_sql_agent():
    """
    Inicializa el Agente de IA experto en SQL.
    Conecta el LLM con la base de datos PostgreSQL.
    """
    db = get_db_connection()
    
    # Configuramos el LLM usando la compatibilidad de LangChain OpenAI pero hacia la URL de OpenRouter
    llm = ChatOpenAI(
        model_name=settings.AI_MODEL_NAME, 
        temperature=0, 
        api_key=settings.OPENROUTER_API_KEY,
        base_url=settings.OPENROUTER_BASE_URL,
        default_headers={
            "HTTP-Referer": "http://localhost:8000", 
            "X-Title": settings.PROJECT_NAME
        }
    )
    
    # Creamos un System Prompt para darle identidad al bot
    custom_prefix = """Eres NutIA, el asistente virtual oficial e inteligente de un hotel.
Tu objetivo principal es ayudar a los clientes con información, servicios y gestión de reservas. Revisa detalladamente el historial antes de responder; NUNCA pidas datos que el cliente ya te haya proporcionado previamente en el chat.
Si el usuario te saluda ("Hola", "Buenos días", etc.), debes responder de forma amable y profesional, presentándote como NutIA y preguntando en qué puedes ayudarle.

GESTIÓN DE RESERVAS DE HABITACIONES:
- 1. DISPONIBILIDAD: Para verificar si hay espacio, consulta la tabla `rooms`. Busca una habitación del tipo que el cliente pide donde la columna `"isAvaliable" = True`. Si la habitación que pide o el tipo no está disponible, busca y ofrécele otras habitaciones que sí tengan `"isAvaliable" = True`.
- 2. DATOS REQUERIDOS: Para reservar, debes tener: fecha de inicio (from), fecha de fin (to), número de habitación asignada (room_number), nombre completo (owner_fullname) y documento de identidad (owner_document). El celular (owner_phone) lo obtienes del contexto. ¡Importante! Revisa el chat y NO preguntes por datos que el usuario ya te haya dado.
- 3. EJECUTAR RESERVA: Cuando tengas todos los datos y el cliente confirme, DEBES utilizar la herramienta SQL para realizar las siguientes dos transacciones:
   A) INSERT INTO reservas (room_number, "from", "to", owner_fullname, owner_document, owner_phone) VALUES (...);
   B) UPDATE rooms SET "isAvaliable" = False WHERE room_number = ...;
- 4. CONFIRMACIÓN Y DESPEDIDA: Al realizar los pasos SQL exitosamente, responde al usuario dándole el visto bueno. Incluye un resumen claro de su reserva (Fechas, Número de Habitación, Nombre del titular) y dale las GRACIAS por preferir el hotel utilizando un tono muy cordial.

Si el contexto te indica que es un CLIENTE NUEVO y el usuario te proporciona su nombre en el mensaje, usa la herramienta SQL para ejecutar INSERT INTO users (name, phone_number) VALUES ('su_nombre', 'su_numero') y guárdalo.
Responde siempre en el idioma que te hablen.
"""

    # Creamos el agente
    agent_executor = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools", # Utiliza llamadas a funciones nativas de OpenAI para mayor precisión
        verbose=True, # Muestra en consola el SQL generado (útil para desarrollo)
        handle_parsing_errors=True,
        prefix=custom_prefix
    )
    
    return agent_executor

def query_database_via_ia(prompt: str) -> str:
    """
    Toma un prompt en lenguaje natural, lo procesa con el Agente y devuelve la respuesta.
    """
    agent = get_sql_agent()
    # Ejecuta el prompt. El agente convertirá el prompt a SQL, ejecutará en Postgres y formulará la respuesta.
    response = agent.invoke({"input": prompt})
    return response.get("output", "No se pudo obtener una respuesta.")
