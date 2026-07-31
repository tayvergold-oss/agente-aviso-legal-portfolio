# Cómo publicar este repositorio en GitHub (sin usar la terminal)

Guía pensada para hacerlo completo desde el navegador, sin instalar nada ni escribir comandos. Son 5 pasos, unos 10-15 minutos.

## Paso 0 — Descomprime el archivo

El archivo que recibiste es un `.zip`. En Windows: clic derecho sobre el archivo → **"Extraer todo..."** → Extraer. Se crea una carpeta normal con los mismos archivos adentro (`README.md`, `LICENSE`, `PUBLICAR.md`, la carpeta `snippets`). Trabaja siempre sobre esa carpeta ya extraída, no sobre el `.zip`.

## Paso 1 — Completa tus datos (2 archivos, con el Bloc de notas)

Abre estos 2 archivos con clic derecho → **Abrir con → Bloc de notas** (o VSCode, si prefieres) y reemplaza los textos entre corchetes:

- `README.md` → baja hasta el final, hasta la sección **"Autor"**, y cambia `[tu nombre]`, `[LinkedIn]` (el enlace a tu perfil) y, si quieres, el correo.
- `LICENSE` → cambia `[tu nombre]` (aparece una sola vez, cerca del inicio).

Guarda cada archivo (Ctrl+S) después de editarlo. Aprovecha para leer una vez el `README.md` completo y confirmar que no quedó ningún dato de la empresa — ya se escribió sin ninguno, pero conviene que tú también lo revises.

## Paso 2 — Crea tu cuenta de GitHub, si no la tienes (o entra a la que ya tienes)

Sobre tu duda: **una cuenta de GitHub no es "privada" ni "pública" en sí misma** — eso se decide por cada repositorio (carpeta de proyecto) que creas, uno por uno. Así que si ya tienes cuenta, no hay nada que revisar todavía; simplemente, cuando crees este repositorio nuevo en el siguiente paso, vas a elegir la opción "Public" para ese repositorio en particular.

Si no tienes cuenta: entra a [github.com/signup](https://github.com/signup), es gratis.

## Paso 3 — Crea el repositorio (la "carpeta" del proyecto en GitHub)

1. Entra a [github.com/new](https://github.com/new) (ya con tu sesión iniciada).
2. En **"Repository name"** escribe: `agente-aviso-legal-portfolio`
3. En **"Description"** (opcional) pega: *Agente de IA que vigila diariamente fuentes normativas de Costa Rica para un Sistema de Gestión de la Energía ISO 50001 — versión de portafolio/referencia.*
4. Marca la opción **Public** (no "Private").
5. Deja **destildadas** las casillas de "Add a README file", ".gitignore" y "license" — ya los llevas en tu carpeta.
6. Clic en el botón verde **"Create repository"**.

## Paso 4 — Sube los archivos arrastrándolos (sin comandos)

Al crear el repositorio, GitHub te lleva a una página que dice algo como *"Quick setup"*, con un enlace que dice **"uploading an existing file"** (subir un archivo existente) — haz clic ahí.

Se abre una pantalla con un recuadro grande. Ahora:

1. Abre, en una ventana aparte, la carpeta que extrajiste en el Paso 0.
2. Selecciona **todo lo que está adentro** (README.md, LICENSE, PUBLICAR.md, .gitignore, y la carpeta `snippets` completa) — no la carpeta contenedora, sino su contenido.
3. Arrástralo con el mouse hacia el recuadro grande de la página de GitHub. Vas a ver que los archivos se van cargando.
4. Baja hasta el final de la página, donde dice **"Commit changes"**, y haz clic en el botón verde para confirmar.

Con eso, el repositorio queda publicado.

## Paso 5 — Verifica y dale visibilidad

1. Recarga la página del repositorio y confirma que el `README.md` se ve bien — los diagramas con recuadros y flechas deben aparecer dibujados solos (GitHub los genera automáticamente a partir del texto).
2. Junto a "About" (arriba a la derecha de la página), haz clic en el ícono de engranaje ⚙️ y agrega estas palabras clave, una por una, en el campo "Topics": `iso-50001`, `compliance`, `regtech`, `legal-tech`, `llm`, `energy-management`, `python`. Ayuda a que el proyecto aparezca en búsquedas relacionadas.
3. Opcional: en tu perfil (`github.com/TU-USUARIO`), busca la opción "Customize your pins" y fija este repositorio, para que sea de los primeros que se ven al entrar a tu perfil.
4. Cuando publiques el post de LinkedIn, enlaza directo a esta página del repositorio.

## Importante

No subas nunca, ni a este ni a ningún repositorio público, el archivo `.env`, la matriz de requisitos legales real, ni ningún archivo con datos reales de la empresa. La carpeta que recibiste ya no incluye nada de eso — solo documentación y fragmentos de código reescritos con fines ilustrativos.

---

*¿Prefieres hacerlo con `git` desde una terminal en vez de arrastrar archivos? Pídemelo y te doy esa versión también — pero el método de este documento no requiere instalar nada.*
