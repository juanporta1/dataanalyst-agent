import asyncio
import os
from dotenv import load_dotenv  # Asegúrate de tener esto instalado
from settings.setup import tools

# Tus librerías de LangChain / LangGraph
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from settings.schemas import FragmentSchema
from langchain_core.messages import SystemMessage, AIMessage

# Cargar variables de entorno (API KEY)
load_dotenv()
