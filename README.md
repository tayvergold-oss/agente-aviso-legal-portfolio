# Agente de Aviso Legal — Vigilancia normativa automatizada para un Sistema de Gestión de la Energía (ISO 50001)

> **EN (short abstract):** An AI-driven compliance-watch agent that monitors Costa Rica's official regulatory sources daily (Official Gazette + the national legal-information system), decides — using an LLM and the company's real energy profile — whether a newly published rule or an amendment to an existing one applies to the organization's Energy Management System (ISO 50001:2018), and raises a same-day alert (email + web dashboard) for human validation. Built solo, end to end: data model, scraping connectors, LLM analysis pipeline, notifier, and a role-based/2FA dashboard. **This repository is a portfolio/reference write-up** — it documents the architecture and design decisions with illustrative, rewritten code; it does not contain the production codebase, real company data, or credentials.

---

## Índice

- [Contexto y problema](#contexto-y-problema)
- [Qué hace el agente](#qué-hace-el-agente)
- [Arquitectura](#arquitectura)
- [Componentes](#componentes)
- [Flujo diario](#flujo-diario)
- [Criterio de aplicabilidad (IA)](#criterio-de-aplicabilidad-ia)
- [Modelo de datos](#modelo-de-datos-simplificado)
- [Seguridad](#seguridad)
- [Decisiones de diseño y aprendizajes](#decisiones-de-diseño-y-aprendizajes)
- [Estado actual](#estado-actual)
- [Nota sobre este repositorio](#nota-sobre-este-repositorio)
- [Autor](#autor)

---

## Contexto y problema

Una empresa manufacturera certificada bajo **ISO 50001:2018** (Sistema de Gestión de la Energía) debe, entre otros requisitos, identificar, tener acceso y evaluar periódicamente el cumplimiento de los **requisitos legales y otros requisitos** aplicables a su eficiencia energética, uso y consumo de energía (cláusulas 4.2 y 9.1.2 de la norma).

Antes de este proyecto, esa identificación dependía de un proveedor externo que enviaba un boletín **quincenal** con los cambios normativos relevantes, actualizado manualmente en una hoja de cálculo. Ese esquema tiene tres limitaciones estructurales:

- **Latencia**: hasta dos semanas entre la publicación oficial de una norma y su identificación.
- **Dependencia total de un tercero**, sin mecanismo interno de verificación.
- **Sin trazabilidad automatizada** de qué se revisó y cuándo — solo el boletín recibido.

Se investigó el mercado de soluciones existentes (plataformas de gestión ISO 50001, asistentes legales de IA locales, plataformas internacionales de "legal register" tipo Enhesa/ERM Libryo/Verisk 3E) y ninguna combina, a un costo razonable, vigilancia diaria de las fuentes normativas costarricenses específicas con un criterio de aplicabilidad ajustado al perfil energético real de una operación industrial concreta. De ahí la decisión de construir una solución a la medida.

## Qué hace el agente

El sistema cumple dos funciones sobre el catálogo de requisitos legales de la organización:

1. **Identificación de normas nuevas** — revisa las publicaciones oficiales del día y usa un modelo de lenguaje (LLM) para determinar si una norma nunca antes vista aplica al Sistema de Gestión de la Energía. Si aplica, la registra como requisito **propuesto**, pendiente de validación humana.
2. **Detección de cambios sobre requisitos vigentes** — revisa si alguna norma ya incorporada al catálogo fue reformada o derogada, analiza el texto completo del cambio con el LLM y, si es relevante, genera una **propuesta de reemplazo** — también pendiente de validación humana.

Ningún hallazgo se incorpora automáticamente al catálogo oficial: todo pasa primero por un panel de control donde una persona aprueba o rechaza cada propuesta.

## Arquitectura

```mermaid
flowchart TD
    subgraph Fuentes oficiales
        A[Diario oficial<br/>publicación diaria]
        B[Sistema de información<br/>jurídica nacional]
    end

    subgraph Recolector
        C[Conector A<br/>descarga + pre-filtro]
        D[Conector B<br/>navegador automatizado]
    end

    subgraph Analizador con IA
        E[Analiza normas nuevas<br/>¿aplica al SGEn?]
        F[Analiza reformas/derogatorias<br/>¿qué cambió y qué tan relevante es?]
    end

    G[(Base de datos<br/>catálogo + historial + alertas)]

    subgraph Aviso y control
        H[Notificador<br/>correo HTML]
        I[Dashboard<br/>2FA + roles + validación humana]
    end

    A --> C --> E
    B --> D --> F
    E --> G
    F --> G
    G --> H
    G --> I
    I -- aprueba / rechaza --> G
```

Principio de diseño: **conectores independientes por fuente**, no un scraper monolítico — agregar una fuente normativa nueva (p. ej. un regulador sectorial) no requiere rediseñar el resto del sistema.

## Componentes

| Componente | Responsabilidad | Tecnología (ilustrativa) |
|---|---|---|
| Modelo de datos | Catálogo de requisitos, historial de publicaciones revisadas, alertas, usuarios | Base de datos relacional, con campos de auditoría (quién validó, cuándo, con qué motivo) |
| Recolector | Descarga/consulta las fuentes oficiales y filtra lo potencialmente relevante | Un conector por fuente, interfaz común (`ConectorBase`) |
| Analizador con IA | Determina aplicabilidad de normas nuevas y relevancia de reformas | Cliente delgado sobre una API de LLM, con el perfil energético de la empresa embebido en el prompt |
| Notificador | Envía el aviso por correo, agrupado por tipo de hallazgo | Plantilla HTML + texto plano |
| Dashboard | Validación humana de propuestas, consulta de histórico, gestión de destinatarios | Aplicación web con autenticación de dos factores y control de roles |

Fragmentos de código **ilustrativos** (reescritos para esta versión de referencia, no extraídos del código real) en [`snippets/`](./snippets):

- [`conector_base.py`](./snippets/conector_base.py) — interfaz común que implementa cada conector de fuente.
- [`analizador_ejemplo.py`](./snippets/analizador_ejemplo.py) — patrón de llamada al LLM para decidir aplicabilidad.
- [`schema_ejemplo.sql`](./snippets/schema_ejemplo.sql) — modelo de datos simplificado (sin datos reales).
- [`dashboard_roles_ejemplo.py`](./snippets/dashboard_roles_ejemplo.py) — patrón de control de acceso por rol en el panel.

## Flujo diario

1. El **Recolector** revisa las fuentes configuradas y descarga las publicaciones nuevas.
2. El **Analizador** evalúa cada publicación: norma nueva → ¿aplica al SGEn?; cambio sobre requisito vigente → ¿qué cambió y sigue rigiendo, o quedó derogado?
3. Si es relevante, el **Notificador** envía el correo y se registra la alerta.
4. El **Dashboard** muestra el histórico y permite **aprobar o rechazar** cada propuesta — con motivo obligatorio en caso de rechazo, como evidencia de auditoría.

## Criterio de aplicabilidad (IA)

El criterio que evalúa el modelo de lenguaje no se limita a "¿esto habla de energía?". Cubre dos supuestos:

- La norma se relaciona con el **uso, consumo o eficiencia energética** de la organización.
- La norma es un **requisito para operar** la planta o sus equipos (autorizaciones, certificaciones, inspecciones), sin que tenga que estar enmarcada como un tema energético.

El segundo supuesto se agregó tras detectar, en producción, un requisito real (una certificación de operación de equipo) que el criterio original no capturaba. Ese ajuste — documentado, con fecha y motivo — es en sí mismo un ejemplo de mejora continua sobre el propio mecanismo de identificación.

Para que la evaluación no sea genérica, el prompt del Analizador incluye un **perfil energético fijo** de la organización (tipo de instalación, combustibles, capacidades de equipos relevantes, usos significativos de energía) — de ahí que el sistema no sea "un chatbot legal", sino un evaluador calibrado contra las condiciones reales de una operación industrial específica.

## Modelo de datos (simplificado)

```mermaid
erDiagram
    REQUISITOS_LEGALES ||--o{ ALERTAS : genera
    PUBLICACIONES_REVISADAS ||--o{ ALERTAS : origina
    REQUISITOS_LEGALES ||--o| REQUISITOS_LEGALES : reemplaza_a

    REQUISITOS_LEGALES {
        int id PK
        string nombre_norma
        string origen "importado | identificado_por_agente"
        string estado "propuesto | vigente | rechazado"
        string motivo_rechazo
        int validado_por FK
        bool activo
    }
    PUBLICACIONES_REVISADAS {
        int id PK
        string fuente
        string identificador_fuente
        date fecha_publicacion
        string estado_analisis
    }
    ALERTAS {
        int id PK
        string tipo_hallazgo "nuevo_requisito | reforma | derogatoria"
        string nivel_relevancia
        string estado "nueva | leida | archivada"
        datetime fecha_notificacion
    }
```

El diseño clave: cuando el Analizador detecta un cambio sobre un requisito **vigente**, nunca lo sobrescribe. Crea una fila nueva (`estado = propuesto`), vinculada al requisito original, que solo lo reemplaza cuando una persona lo aprueba. Esto conserva el historial completo de cada requisito y de cada decisión tomada sobre él.

## Seguridad

- Autenticación con usuario/contraseña (hash, nunca texto plano) + **verificación en dos pasos** (TOTP, compatible con apps tipo Google/Microsoft Authenticator).
- Dos roles: quien puede **validar/rechazar** propuestas y gestionar destinatarios, y quien solo **consulta**.
- Todo rechazo de una propuesta exige un motivo escrito — evidencia de auditoría de por qué un hallazgo no se incorporó al catálogo oficial.
- Ninguna fila se elimina físicamente (destinatarios, requisitos reemplazados); se marca como inactiva, preservando el historial completo.

## Decisiones de diseño y aprendizajes

Algunos hallazgos técnicos reales del desarrollo, sin relación con datos de ninguna empresa específica:

- **Un sitio gubernamental de consulta legal bloqueaba sistemáticamente las peticiones HTTP simples** (`requests`), incluso replicando cookies de sesión y encabezados de navegador real. Un navegador automatizado real (Playwright/Chromium) sí tuvo éxito de inmediato — lección: cuando un sitio depende fuertemente de JavaScript/anti-bot, simular un navegador real puede ser más simple que tratar de replicar su protocolo interno.
- **Vincular un código interno de catálogo con el identificador real de una norma en una base de datos externa es más difícil de lo que parece.** Una primera versión (búsqueda por palabras clave en texto libre) produjo una vinculación incorrecta real: un término genérico coincidió por casualidad con una norma no relacionada. La solución robusta fue un mecanismo en niveles — excepciones confirmadas manualmente → búsqueda estructurada por número con validación cruzada por nombre → palabras clave solo como respaldo — validado al 100% contra el catálogo real.
- **Toda propuesta generada por IA pasa por aprobación humana antes de afectar cualquier dato "oficial".** Ninguna fila vigente se modifica directamente; se crea una propuesta enlazada, y el reemplazo real ocurre solo cuando una persona lo aprueba explícitamente — un patrón de "human-in-the-loop" que resultó esencial para la confianza del usuario final en un dominio donde un falso positivo o negativo tiene consecuencias reales.
- **Cuando una fuente cambia de plataforma sin aviso** (migración de un sistema legado a uno nuevo), el mecanismo de scraping/consulta debe rediseñarse desde cero — no es un ajuste menor. Vale la pena aislar ese código en un conector independiente, precisamente para que ese tipo de cambio no obligue a tocar el resto del sistema.

## Estado actual

El sistema está validado con datos y publicaciones reales: los conectores de recolección, el análisis con IA (incluyendo una reforma normativa real detectada de punta a punta), el envío de notificaciones y el panel de control con autenticación y validación de propuestas están completos y en operación. El componente de despliegue en infraestructura en la nube está en progreso.

## Nota sobre este repositorio

Este repositorio es una **versión de referencia / portafolio**, escrita para documentar la arquitectura y las decisiones técnicas del proyecto. No contiene:

- El código fuente de producción real.
- Datos, nombres, credenciales o información de ninguna empresa.
- El perfil energético real ni la matriz de requisitos legales real que usa el sistema en producción.

Los fragmentos en [`snippets/`](./snippets) son ilustrativos: fueron reescritos para esta publicación con el único fin de mostrar el patrón de diseño usado, no copiados del código real.

## Autor

Desarrollado de principio a fin (modelo de datos, conectores de recolección, integración con IA, notificador y dashboard) por **[Jaime Tayver Ordoñez]** — [linkedin.com/in/jaime-tayver-22023924] · [tayvergold@gmail.com].

---

*Licencia: MIT para el contenido de este repositorio (documentación y fragmentos ilustrativos). Ver [LICENSE](./LICENSE).*
