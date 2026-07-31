"""
Ejemplo ilustrativo — patrón de uso de un LLM para decidir si una publicación
normativa aplica a un Sistema de Gestión de la Energía (SGEn).

Reescrito para esta versión de referencia: no incluye el prompt real, el
perfil energético real de ninguna empresa, ni las llaves de API. Muestra
únicamente la forma en que se estructura la llamada y cómo se interpreta
la respuesta.
"""

import json
from dataclasses import dataclass


# El perfil energético real vive en un único archivo de configuración,
# editable sin tocar el resto del Analizador — así, si cambian datos reales
# de la operación (capacidad de un equipo, tipo de combustible, etc.), solo
# se actualiza ese archivo.
PERFIL_ENERGETICO_EJEMPLO = {
    "tipo_instalacion": "planta de manufactura de alimentos",
    "combustibles": ["GLP", "diésel"],
    "usos_significativos_de_energia": [
        "generación de vapor (caldera)",
        "intercambiadores de calor de proceso",
        "líneas de producción",
    ],
}

CRITERIO_APLICABILIDAD = """
Una norma aplica al Sistema de Gestión de la Energía si:
(a) se relaciona con el uso, consumo o eficiencia energética de la operación, o
(b) constituye un requisito para operar la planta o sus equipos
    (autorizaciones, certificaciones, inspecciones), aunque no esté
    enmarcada como un tema energético.
"""


@dataclass
class HallazgoAnalizador:
    aplica: bool
    categoria: str
    nivel_relevancia: str  # alta | media | baja
    resumen: str


def construir_prompt(texto_publicacion: str, perfil: dict) -> str:
    """Arma el prompt que se envía al modelo de lenguaje, combinando el
    criterio de aplicabilidad, el perfil energético de la organización y el
    fragmento de la publicación a evaluar."""
    return f"""
Eres un analista que evalúa si una publicación normativa aplica al Sistema de
Gestión de la Energía (SGEn) de la siguiente organización.

Perfil de la organización:
{json.dumps(perfil, ensure_ascii=False, indent=2)}

Criterio de aplicabilidad:
{CRITERIO_APLICABILIDAD}

Publicación a evaluar:
\"\"\"{texto_publicacion}\"\"\"

Responde ÚNICAMENTE con un JSON con esta forma:
{{"aplica": true|false, "categoria": "...", "nivel_relevancia": "alta|media|baja", "resumen": "..."}}
""".strip()


def interpretar_respuesta(respuesta_cruda: str) -> HallazgoAnalizador:
    """
    Interpreta la respuesta del modelo como JSON.

    Nota de un problema real encontrado en producción: algunos modelos
    envuelven la respuesta en un bloque de markdown (```json ... ```) aunque
    se les pida JSON puro. Hay que limpiar ese bloque antes de interpretar
    la respuesta, o falla con un error de formato en casos que en realidad
    son válidos.
    """
    texto_limpio = respuesta_cruda.strip()
    if texto_limpio.startswith("```"):
        texto_limpio = texto_limpio.split("```")[1]
        if texto_limpio.startswith("json"):
            texto_limpio = texto_limpio[len("json"):]

    datos = json.loads(texto_limpio)
    return HallazgoAnalizador(
        aplica=datos["aplica"],
        categoria=datos.get("categoria", ""),
        nivel_relevancia=datos.get("nivel_relevancia", "baja"),
        resumen=datos.get("resumen", ""),
    )


def analizar_publicacion(texto_publicacion: str, llamar_modelo_llm) -> HallazgoAnalizador:
    """
    `llamar_modelo_llm` es una función inyectada (cliente real de la API del
    modelo, omitido aquí) que recibe un prompt y devuelve texto.
    """
    prompt = construir_prompt(texto_publicacion, PERFIL_ENERGETICO_EJEMPLO)
    respuesta = llamar_modelo_llm(prompt)
    return interpretar_respuesta(respuesta)
