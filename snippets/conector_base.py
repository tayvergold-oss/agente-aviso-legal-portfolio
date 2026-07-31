"""
Ejemplo ilustrativo — interfaz común para los conectores de recolección de fuentes.

Este archivo NO es parte del código de producción real: se reescribió para esta
versión de referencia, con nombres genéricos, únicamente para mostrar el patrón
de diseño usado (un conector independiente por fuente normativa, todos
implementando la misma interfaz).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


@dataclass
class PublicacionEncontrada:
    """Representa una publicación normativa detectada por un conector."""
    fuente: str                 # p. ej. "diario_oficial", "sistema_juridico_nacional"
    identificador_fuente: str   # identificador único dentro de esa fuente
    fecha_publicacion: date
    titulo: str
    tipo_norma: str             # Ley / Decreto / Reglamento / Resolución / Otro
    extracto_relevante: str     # solo el fragmento pertinente, no el documento completo
    referencia_url: str
    requisito_relacionado_id: int | None = None  # si es una reforma sobre un requisito ya vigente


class ConectorBase(ABC):
    """
    Interfaz que debe implementar cada conector de fuente normativa.

    El principio de diseño es que agregar una fuente nueva (p. ej. un regulador
    sectorial) solo requiere una clase nueva que implemente esta interfaz —
    no un cambio al resto del sistema (Analizador, Notificador, Dashboard).
    """

    @abstractmethod
    def ejecutar(self) -> list[PublicacionEncontrada]:
        """Revisa la fuente, filtra lo potencialmente relevante y devuelve
        las publicaciones nuevas encontradas desde la última ejecución."""
        raise NotImplementedError

    @abstractmethod
    def nombre_fuente(self) -> str:
        raise NotImplementedError


class ConectorDiarioOficialEjemplo(ConectorBase):
    """
    Ejemplo simplificado de un conector de descarga directa (HTTP + parseo de
    documento), para una fuente que publica una edición diaria descargable.

    En la implementación real, este tipo de conector aplica además un
    pre-filtro por palabras clave (configurable) antes de considerar enviar
    cualquier fragmento al Analizador con IA — evita gastar tiempo de
    procesamiento y llamadas al modelo en publicaciones sin relación alguna
    con el sistema de gestión de la energía.
    """

    PALABRAS_CLAVE = ["energía", "caldera", "combustible", "eficiencia energética"]

    def nombre_fuente(self) -> str:
        return "diario_oficial"

    def ejecutar(self) -> list[PublicacionEncontrada]:
        documento_del_dia = self._descargar_edicion_de_hoy()
        fragmentos = self._buscar_coincidencias(documento_del_dia, self.PALABRAS_CLAVE)
        return [self._a_publicacion(f) for f in fragmentos]

    def _descargar_edicion_de_hoy(self):
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")

    def _buscar_coincidencias(self, documento, palabras_clave):
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")

    def _a_publicacion(self, fragmento) -> PublicacionEncontrada:
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")


class ConectorConsultaJuridicaEjemplo(ConectorBase):
    """
    Ejemplo simplificado de un conector contra un sistema de consulta jurídica
    que no ofrece boletín ni API, y que requiere automatización de navegador
    real (en vez de peticiones HTTP simples) porque bloquea ese tipo de tráfico.

    Vincula cada requisito del catálogo con la norma real mediante un
    mecanismo en niveles (ver README, sección "Decisiones de diseño"):
    excepciones confirmadas manualmente → búsqueda estructurada por número
    con validación cruzada por nombre → palabras clave como respaldo.
    """

    def nombre_fuente(self) -> str:
        return "sistema_juridico_nacional"

    def ejecutar(self) -> list[PublicacionEncontrada]:
        cambios = []
        for requisito in self._catalogo_vigente_a_revisar():
            version_actual = self._consultar_version_vigente(requisito)
            if version_actual != requisito.version_conocida:
                cambios.append(self._registrar_cambio(requisito, version_actual))
        return cambios

    def _catalogo_vigente_a_revisar(self):
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")

    def _consultar_version_vigente(self, requisito):
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")

    def _registrar_cambio(self, requisito, version_nueva) -> PublicacionEncontrada:
        raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")
