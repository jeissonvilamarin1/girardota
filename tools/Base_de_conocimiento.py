"""
Tool: Base de Conocimiento (RAG con Supabase)
Permite buscar información en la base de conocimientos de DATAPATH.

Autor: Ing. Kevin Inofuente Colque - DataPath
"""

import os
from dotenv import load_dotenv, find_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_core.tools import tool
from supabase import create_client

load_dotenv(find_dotenv())

# ============================================
# CONFIGURACIÓN DE SUPABASE
# ============================================
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not all([SUPABASE_URL, SUPABASE_KEY]):
    raise ValueError(
        "❌ Faltan variables de Supabase en .env\n"
        "Requeridas: SUPABASE_URL, SUPABASE_SERVICE_KEY"
    )

supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
embedding_model = OpenAIEmbeddings(model='text-embedding-ada-002')

# Nombre de la tabla y de la funcion de busqueda vectorial (pgvector)
TABLA_DOCUMENTOS = "documents_langchain_asistente_de_informacion"
FUNCION_BUSQUEDA = "match_documents_langchain_asistente_de_informacion"


# ============================================
# FUNCIONES INTERNAS
# ============================================
def buscar_en_base_conocimiento_interno(query: str, top_k: int = 5) -> str:
    """
    Función interna de búsqueda RAG.

    La similitud la calcula pgvector dentro de Postgres usando el índice
    vectorial: solo viajan los top_k resultados, no la tabla completa.

    Args:
        query: Consulta de búsqueda
        top_k: Número de documentos a retornar

    Returns:
        str: Información encontrada formateada
    """
    try:
        query_embedding = embedding_model.embed_query(query)

        result = supabase_client.rpc(
            FUNCION_BUSQUEDA,
            {
                "query_embedding": query_embedding,
                "match_count": top_k,
                "filter": {},
            },
        ).execute()

        if not result.data:
            return "No encontré información relevante en la base de conocimientos."

        contexto = "Información encontrada:\n\n"
        for i, doc in enumerate(result.data, 1):
            contexto += f"[{i}] (Relevancia: {doc['similarity']:.0%})\n{doc['content']}\n\n"

        return contexto

    except Exception as e:
        return f"Error al buscar: {str(e)}"


# ============================================
# TOOL EXPORTABLE
# ============================================
@tool
def buscar_informacion_tramites(consulta: str) -> str:
    """
    Busca información sobre TRAMITES en la base de conocimientos.
    Usa esta herramienta cuando el usuario pregunte sobre:
    - Los requisitos.
    - Propósitos.
    - Tiempos de respuesta.
    - Costos y cuentas bancarias de los trámites administrativos.
    y toda información oficial ante las distintas secretarias del Municipio de Girardota, Colombia.
    
    Args:
        consulta: La pregunta o tema a buscar
    """
    print(f"   🔍 Buscando: '{consulta}'")
    resultado = buscar_en_base_conocimiento_interno(consulta)
    return resultado
