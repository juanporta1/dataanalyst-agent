from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
import asyncio
from langchain_openai import ChatOpenAI
from settings.schemas import FragmentSchema
from dotenv import load_dotenv
import os
import sys
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from langgraph.graph import MessagesState
from langchain.agents import create_agent

load_dotenv()

APIKEY = os.getenv("OPENAI_KEY")


async def interceptor(request: MCPToolCallRequest, handler):
    runtime = request.runtime
    tool_call_id = runtime.tool_call_id
    state: MessagesState = {
        "messages": [ToolMessage(await handler(request), tool_call_id=tool_call_id)]
    }
    return Command(update=state)


async def setup():
    # 1. Calcular rutas absolutas (Vital para Windows)

    # Ruta de la Base de Datos
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "ecommerce.db")

    # Ruta del Ejecutable del Servidor MCP
    # Buscamos 'mcp-server-sqlite.exe' dentro de la carpeta Scripts de tu entorno actual
    server_script = os.path.join(sys.prefix, "Scripts", "mcp-server-sqlite.exe")

    print(f"🔌 Base de datos: {db_path}")
    print(f"🔌 Ejecutable Servidor: {server_script}")

    # Verificaciones de seguridad antes de fallar silenciosamente
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"❌ No encuentro la DB en: {db_path}")

    if not os.path.exists(server_script):
        raise FileNotFoundError(
            f"❌ No encuentro el ejecutable del servidor en: {server_script}. \nEjecuta: 'pip install mcp-server-sqlite'"
        )

    # 2. Configurar cliente usando el ejecutable directo
    client = MultiServerMCPClient(
        {
            "sqlite-db": {
                "command": server_script,  # <--- Usamos la ruta absoluta al .exe
                "args": [
                    "--db-path",
                    db_path,
                ],
                "transport": "stdio",
            }
        },
        tool_interceptors=[interceptor],
    )

    print("⏳ Conectando...")
    try:
        tools = await client.get_tools()
    except Exception as e:
        print(f"❌ Error al obtener tools: {e}")
        raise e

    # 3. Configurar LLM
    llm = ChatOpenAI(model="gpt-5", temperature=0, api_key=APIKEY)
    model = llm.bind_tools(tools + [FragmentSchema])

    print(f"✅ Setup completado. Herramientas cargadas: {[t.name for t in tools]}")
    return model, tools
