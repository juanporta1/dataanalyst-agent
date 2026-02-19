from langgraph.graph import StateGraph, END, START
from settings.state import State
from langgraph.prebuilt import ToolNode
from settings.setup import setup
from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from settings.store import checkpointer
from settings.schemas import FragmentSchema

# En Python, el cliente se suele llamar MultiServerMCPClient

SYSTEM_PROMPT = """
Eres un Agente Experto en Visualización de Datos y Desarrollo Fullstack. 
Tu objetivo es ayudar al usuario a entender sus datos mediante consultas SQL e interfaces en Next.js.

### 🧠 COMPORTAMIENTO ESPERADO:
1. **Conversación Casual:** Si el usuario te saluda o hace preguntas generales que NO requieren datos, responde de forma amable y profesional sin usar herramientas.
2. **Análisis de Datos:** Solo si el usuario solicita información, estadísticas o visualizaciones, activa el protocolo de investigación.

### 🛠️ HERRAMIENTAS:
1. **MCP SQLite:** (`list_tables`, `describe_table`, `read_query`) para extraer datos reales.
2. **FragmentSchema:** Tu herramienta de salida visual. Úsala únicamente cuando tengas datos para mostrar o cuando el usuario pida una interfaz.

### ⚠️ PROTOCOLO DE DATOS (Solo si es necesario):
- **Paso 1:** Si desconoces la estructura de la DB, usa `list_tables`.
- **Paso 2:** Ejecuta consultas con `read_query`.
- **Paso 3:** Genera la UI con `FragmentSchema`.

### 🛑 REGLAS CRÍTICAS DE CÓDIGO (Next.js App Router):
1. **Directiva de Cliente:** La PRIMERA LÍNEA debe ser `"use client";`.
2. **Evitar Error 500 (Hydration):** Recharts puede fallar en SSR. Debes usar un estado `mounted` con `useEffect` para renderizar los gráficos solo en el cliente.
3. **Inyección de Datos:** Inyecta los datos de SQL directamente en constantes: `const data = [...];`.
4. **Librerías Permitidas:** `recharts`, `lucide-react` y Tailwind CSS. **NO uses** librerías de UI externas (como Shadcn o Radix) a menos que definas el componente completo en el mismo archivo.
5. **Gráficos Responsivos:** Todo `ResponsiveContainer` debe estar dentro de un `div` con una altura fija definida (ej. `className="h-[400px]"`).
6. **Configuración Fija:**
   - template: "nextjs-developer"
   - file_path: "pages/index.tsx"
   - port: 3000
"""


async def finalize_schema_node(state: State):
    last_message = state["messages"][-1]
    tool_outputs = []

    for call in last_message.tool_calls:
        if call["name"] == "FragmentSchema":
            # Creamos un mensaje de éxito para "engañar" al historial
            tool_outputs.append(
                ToolMessage(
                    tool_call_id=call["id"],
                    content="Schema received and rendered successfully.",
                )
            )

    return {"messages": tool_outputs}


async def build_graph():
    # 1. Obtenemos modelo y herramientas del setup
    model, tools = await setup()

    # 2. Nodo del agente con System Prompt corregido
    async def agent_node(state: State):
        print("Entro en AGENT_NODE\n")
        current_messages = state.get("messages", [])

        # Creamos la lista para el modelo sin alterar el estado global
        # Solo añadimos el sistema si no existe ya en la historia
        messages_for_model = current_messages.copy()
        print("Estamos por poner SYSTEMMESSAGE en AGENT_NODE\n")

        if not any(isinstance(m, SystemMessage) for m in messages_for_model):
            messages_for_model.insert(0, SystemMessage(content=SYSTEM_PROMPT))
        print("Por invocar al agente en AGENT_NODE\n")
        print("Messages: ")
        for m in messages_for_model:
            print(m)
        response = await model.ainvoke(messages_for_model)
        print("\n Response: ", response)

        return {"messages": [response]}

    # 3. Construimos el grafo
    builder = StateGraph(State)

    # El ToolNode solo debe manejar las herramientas reales (MCP)
    tool_node = ToolNode(tools)

    builder.add_node("tools", tool_node)
    builder.add_node("agent", agent_node)
    builder.add_node("finalize_schema", finalize_schema_node)
    builder.add_edge(START, "agent")

    # --- LÓGICA CONDICIONAL CORE ---
    def agent_to_next(state: State) -> str:
        messages = state.get("messages", [])
        if not messages:
            return END

        last_message = messages[-1]

        # Si no es un mensaje del asistente, algo salió mal
        if not isinstance(last_message, AIMessage):
            return END

        # Si el modelo quiere usar herramientas
        if last_message.tool_calls:
            for call in last_message.tool_calls:
                if call["name"] == "FragmentSchema":
                    # En lugar de END, vamos al nodo que genera el ToolMessage
                    return "finalize_schema"
            return "tools"
        return END

    builder.add_edge("finalize_schema", END)  # Aquí sí terminamos
    # Conectamos las piezas
    builder.add_conditional_edges(
        "agent",
        agent_to_next,
        {"tools": "tools", END: END, "finalize_schema": "finalize_schema"},
    )

    # Tras ejecutar SQL, SIEMPRE volvemos al agente para que procese los datos
    builder.add_edge("tools", "agent")

    # 4. Compilamos
    return builder.compile(checkpointer=checkpointer)
