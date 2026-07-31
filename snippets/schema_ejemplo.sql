-- Ejemplo ilustrativo — modelo de datos simplificado, sin datos reales.
-- Reescrito para esta versión de referencia: nombres de columnas y
-- restricciones equivalentes en espíritu al esquema real, pero sin ningún
-- valor, comentario interno o dato específico de una empresa.

CREATE TABLE requisitos_legales (
    id                  SERIAL PRIMARY KEY,
    nombre_norma        TEXT NOT NULL,
    codigo_norma        VARCHAR(50),                 -- código de ley/decreto, si aplica
    clasificacion       VARCHAR(20) CHECK (clasificacion IN ('legal', 'otro')),
    categoria           VARCHAR(100),                -- energía, requisito para operar, etc.
    descripcion         TEXT,
    origen              VARCHAR(30) CHECK (origen IN ('importado', 'identificado_por_agente')),
    estado              VARCHAR(20) CHECK (estado IN ('propuesto', 'vigente', 'rechazado'))
                        DEFAULT 'propuesto',
    motivo_rechazo      TEXT,                        -- obligatorio al rechazar, evidencia de auditoría
    reemplaza_a_id      INTEGER REFERENCES requisitos_legales(id),
    validado_por        INTEGER,                     -- referencia a la cuenta que aprobó/rechazó
    fecha_validacion    TIMESTAMP,
    activo              BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion      TIMESTAMP NOT NULL DEFAULT NOW(),
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE publicaciones_revisadas (
    id                   SERIAL PRIMARY KEY,
    fuente               VARCHAR(50) NOT NULL,        -- p. ej. 'diario_oficial', 'sistema_juridico_nacional'
    identificador_fuente VARCHAR(150) NOT NULL,
    fecha_publicacion    DATE NOT NULL,
    titulo               TEXT NOT NULL,
    extracto_relevante   TEXT,                        -- solo el fragmento pertinente
    referencia_url       TEXT,
    requisito_id         INTEGER REFERENCES requisitos_legales(id),
    estado_analisis      VARCHAR(30) CHECK (estado_analisis IN ('pendiente', 'procesado', 'error'))
                         DEFAULT 'pendiente',
    fecha_revision       TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (fuente, identificador_fuente)
);

CREATE TABLE alertas (
    id                 SERIAL PRIMARY KEY,
    publicacion_id     INTEGER NOT NULL REFERENCES publicaciones_revisadas(id),
    requisito_id       INTEGER NOT NULL REFERENCES requisitos_legales(id),
    tipo_hallazgo      VARCHAR(30) CHECK (tipo_hallazgo IN ('nuevo_requisito', 'reforma', 'derogatoria')),
    nivel_relevancia   VARCHAR(20) CHECK (nivel_relevancia IN ('alta', 'media', 'baja')),
    resumen_cambio     TEXT NOT NULL,
    estado             VARCHAR(20) CHECK (estado IN ('nueva', 'leida', 'archivada')) DEFAULT 'nueva',
    fecha_notificacion TIMESTAMP,
    fecha_creacion     TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE usuarios (
    id            SERIAL PRIMARY KEY,
    nombre        VARCHAR(150) NOT NULL,
    correo        VARCHAR(150) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    secret_2fa    TEXT,                               -- generado en el primer inicio de sesión
    rol           VARCHAR(20) CHECK (rol IN ('administrador', 'lector')) NOT NULL
);

CREATE TABLE destinatarios (
    id     SERIAL PRIMARY KEY,
    nombre VARCHAR(150),
    correo VARCHAR(150) UNIQUE NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE               -- nunca se borra físicamente: preserva historial
);
