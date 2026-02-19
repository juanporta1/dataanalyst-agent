from pydantic import BaseModel, Field
from typing import List, Optional


class FragmentSchema(BaseModel):
    """Esquema para generar interfaces en Next.js (Fragments)."""

    commentary: str = Field(
        description="Explicación detallada de la query SQL y los datos visualizados."
    )
    # CAMBIO 1: Template para Next.js
    template: str = Field(
        description="Template a usar. SIEMPRE debe ser 'nextjs-developer'.",
        default="nextjs-developer",
    )
    title: str = Field(description="Título corto del fragmento.")
    description: str = Field(description="Descripción corta.")

    additional_dependencies: List[str] = Field(
        description="Dependencias npm extras (ej: ['recharts', 'lucide-react', 'clsx', 'tailwind-merge'])."
    )
    has_additional_dependencies: bool = Field(
        description="True si hay dependencias extra."
    )
    install_dependencies_command: str = Field(description="Comando npm install.")

    # CAMBIO 2: Puerto 3000
    port: int = Field(
        description="Puerto del fragmento. SIEMPRE debe ser 3000 para Next.js.",
        default=3000,
    )
    # CAMBIO 3: Ruta App Router
    file_path: str = Field(
        description="Ruta del archivo. SIEMPRE debe ser 'pages/index.tsx'.",
        default="pages/index.tsx",
    )

    code: str = Field(
        description="El código Next.js completo. DEBE incluir 'use client' al inicio si usa hooks o librerías de UI."
    )
