from fastapi import FastAPI
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from graph import build_graph  # Importamos la función constructora
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from datetime import datetime

# Variable global para guardar el grafo una vez cargado
graph_app = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- AL INICIAR LA APP ---
    global graph_app
    print("🚀 Iniciando conexión con MCP y construyendo Agente...")
    graph_app = await build_graph()  # <--- Aquí ocurre la magia sin errores
    yield
    # --- AL APAGAR LA APP ---
    print("👋 Cerrando conexiones...")


app = FastAPI(lifespan=lifespan)


@app.post("/v1/chat/completions")
async def invoke(body: dict):
    # 1. Extraer el mensaje y el thread_id
    # Es mejor usar el thread_id que viene del frontend para mantener la memoria real
    thread_id = "xdlol"
    user_content = body["messages"][-1]["content"][-1]["text"]

    print(f"--- Ejecutando consulta para Thread: {thread_id} ---")
    print(f"User: {user_content}")
    print(body)
    # 2. Invocación al Grafo
    # IMPORTANTE: Pasamos el diccionario de entrada
    output_state = await graph_app.ainvoke(
        {"messages": [HumanMessage(content=user_content)]},
        config={"configurable": {"thread_id": {thread_id}}},
    )

    messages = output_state["messages"]
    # 4. Buscamos el último AIMessage que tenga tool_calls (específicamente FragmentSchema)
    # Iteramos la lista al revés para encontrar el más reciente
    target_tool_call = None
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                if call["name"] == "FragmentSchema":
                    target_tool_call = call
                    break
        if target_tool_call:
            break

    # 5. CASO A: Encontramos el esquema en la historia
    if target_tool_call:
        print("✨ Generado FragmentSchema con éxito (recuperado de historia)")

        args = dict(target_tool_call.get("args") or {})
        args.update(
            {"userID": body.get("userID", ""), "teamID": body.get("teamID", "")}
        )

        return JSONResponse(content=args)

    # 6. CASO B: Respuesta de texto puro
    # Si no hubo tool_calls, el último mensaje es el comentario
    return {
        "commentary": messages[-1].content,
    }
