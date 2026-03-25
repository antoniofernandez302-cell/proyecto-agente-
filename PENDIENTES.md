# Mercado Insight — Tareas Pendientes
> Generado el 20/03/2026. Leer antes de abrir Claude para continuar el desarrollo.

---

## Contexto rápido

App financiera personal en Python + Streamlit. 13 páginas, multi-usuario con auth, SQLite, IA (Claude Sonnet).
**Directorio:** `c:/Users/usuariouc/OneDrive - UNICAN - Estudiantes/Escritorio/proyecto agente/`
**Lanzar:** doble-click en `Abrir Mercado Insight.bat`

---

## 🔴 PENDIENTE 1 — Elegir modelo de IA para informes (decisión de coste)

**Situación actual:** Se cambió de Groq (gratis) a Claude Sonnet 4.6 (de pago, ~€0.03-0.05/informe).
**Archivo afectado:** `services/report_generator.py`

**Opciones disponibles:**

| Opción | Modelo | Coste | Calidad |
|--------|--------|-------|---------|
| A | Groq — Llama 3.3 70B (`llama-3.3-70b-versatile`) | GRATIS | Buena pero inferior |
| B | Claude Haiku 4.5 (`claude-haiku-4-5-20251001`) | ~€0.003/informe | Buena, muy rápido |
| C | Claude Sonnet 4.6 (**actual**) | ~€0.03-0.05/informe | Excelente |

**Qué hacer:** Decirle a Claude que implemente la opción elegida en `services/report_generator.py`.
- Para Groq: `pip install groq`, usar `GROQ_API_KEY` en `.env`
- Para Haiku: cambiar `MODEL = "claude-haiku-4-5-20251001"` en `report_generator.py`

---

## 🟠 PENDIENTE 2 — Rediseño UX: home como dashboard personal

**Problema identificado:** La app tiene 13 módulos sin jerarquía clara. Un usuario nuevo no sabe por dónde empezar.

**Propuesta de reorganización en `app.py`:**

Convertir la home pública en un **dashboard personal** cuando el usuario está logueado:
- Sección superior: resumen de cartera (valor total, rentabilidad del día, alertas watchlist)
- Sección central: briefing diario (ya existe, moverlo aquí)
- Sección inferior: acceso rápido al Agente IA + últimos informes generados

**Agrupación de módulos propuesta (en sidebar o nav):**
```
📊 Mi Inversión     → Cartera + Watchlist
🔍 Análisis         → Informes + Value Investing + Comparador
🤖 IA               → Agente IA
📈 Mercados         → Precios + Noticias
🛠 Herramientas     → Simulaciones
```

**Archivos a modificar:** `app.py`, `services/sidebar.py`

---

## 🟠 PENDIENTE 3 — Identidad visual coherente

**Problema:** Hay inconsistencias de color/estilo entre páginas. No hay favicon ni logo unificado.

**Qué implementar:**
1. Definir paleta de colores corporativa en `services/sidebar.py` como constantes CSS (color primario, secundario, fondo, texto)
2. Añadir favicon a `app.py` con `st.set_page_config(page_icon="📈")` — ya puede estar, verificar
3. Revisar que todas las páginas usen el mismo CSS base de `GLOBAL_CSS` (en sidebar.py)
4. Añadir nombre "Mercado Insight" visible en la home con tipografía consistente

---

## 🟡 PENDIENTE 4 — Onboarding para usuarios nuevos

**Problema:** Un usuario nuevo llega a la app y no sabe qué hacer primero.

**Propuesta sencilla:**
- En `app.py`, si `get_portfolio(user_id)` está vacío Y no hay sesiones de chat, mostrar un banner de bienvenida con 3 pasos:
  1. "Añade tus primeras acciones a la cartera"
  2. "Genera tu primer informe"
  3. "Pregúntale al Agente IA"
- Dismissable con `st.session_state["onboarding_dismissed"] = True`

**Archivo a modificar:** `app.py`

---

## 🟡 PENDIENTE 5 — Hacer el Agente IA más prominente

**Problema:** El Agente IA es el módulo más diferenciador pero está enterrado como `pages/4_Agente_IA.py`.

**Propuesta:**
- En la home (app.py), añadir un widget de "Pregunta rápida al IA" — un input pequeño que redirige a Agente IA con la pregunta pre-cargada en session_state
- En el grid de módulos, destacar visualmente el Agente IA (tarjeta más grande o diferente color)

**Archivos a modificar:** `app.py`, `pages/4_Agente_IA.py`

---

## 🟡 PENDIENTE 6 — Briefing diario: regenerar con Claude

**Acción inmediata (manual):** El briefing actual puede estar cacheado con el modelo Groq antiguo.
Solución: abrir la app → Home → hacer clic en "🔄 Actualizar" para forzar regeneración con Claude Sonnet.

**Mejora técnica pendiente (código):** En `app.py`, añadir indicador de cuándo se generó el último briefing y con qué modelo, para saber si está actualizado.

---

## 🟢 PENDIENTE 7 (menor) — Notificaciones por email del briefing

**Idea aplazada:** Enviar el briefing diario por email al cierre del mercado europeo (17:35h).
**Problema técnico:** Streamlit no tiene scheduler nativo. Soluciones posibles:
- Script Python separado (`scripts/send_briefing.py`) + cron job / Tarea de Windows
- APScheduler en un hilo background (frágil en Streamlit)

**Dejar para cuando la app esté desplegada en servidor**, no prioritario en localhost.

---

## 🟢 PENDIENTE 8 (menor) — Despliegue público

**Opciones viables:**
1. **Streamlit Community Cloud** (gratis) — subir repo a GitHub privado + conectar. Limitación: 1GB RAM.
2. **Railway.app** (~$5/mes) — más potente, fácil deploy desde GitHub.
3. **VPS propio** (Hetzner ~€4/mes) — máximo control.

**Prerequisitos antes de desplegar:**
- Mover `ANTHROPIC_API_KEY` a variables de entorno del servidor (NO en código)
- Revisar `data/finagent.db` — en producción usar PostgreSQL o mantener SQLite con volumen persistente
- Añadir `requirements.txt` actualizado

---

## Estado actual del proyecto (lo que YA funciona)

| Módulo | Estado |
|--------|--------|
| Home + Briefing diario IA | ✅ Completo |
| Informes top-down (Macro→Sector→Valores) | ✅ Completo |
| Mercados (precios + velas) | ✅ Completo |
| Cartera multi-usuario (CRUD + historia vs S&P500) | ✅ Completo |
| Value Investing (DCF + Scorecard + Screener) | ✅ Completo |
| Agente IA (chat + memoria SQLite) | ✅ Completo |
| Noticias RSS | ✅ Completo |
| Comparador de valores | ✅ Completo |
| Simulaciones (interés compuesto + Monte Carlo) | ✅ Completo |
| Watchlist | ✅ Completo |
| Login / Registro multi-usuario | ✅ Completo |
| Foro Comunidad | ✅ Completo |
| Panel Admin | ✅ Completo |
| Perfil de usuario | ✅ Completo |

---

## Cómo continuar en la próxima sesión con Claude

Pega esto al inicio de la conversación:

> "Continúa con las mejoras pendientes de Mercado Insight según el archivo PENDIENTES.md.
> Empieza por [PENDIENTE X — nombre]. El directorio es
> `c:/Users/usuariouc/OneDrive - UNICAN - Estudiantes/Escritorio/proyecto agente/`"

O simplemente di: **"Sigue con los pendientes del PENDIENTES.md, empieza por el más prioritario"**
