# Mercado Insight — Estatutos del Proyecto

> Documento vivo. Registra decisiones, hoja de ruta y estado actual.
> Última actualización: Marzo 2026

---

## 1. Identidad del Proyecto

**Nombre:** Mercado Insight
**Descripción:** Aplicación web de análisis financiero personal con inteligencia artificial. Orientada a inversores particulares con enfoque en value investing.
**Propósito:** Proporcionar análisis de calidad institucional (informes top-down, análisis fundamental, simulaciones) de forma accesible y sin depender de servicios de pago.
**Filosofía:** Educativa, transparente, local. No es asesoramiento financiero regulado.
**Motor IA (Informes):** Claude Sonnet 4.6 (`claude-sonnet-4-6`) — Anthropic
**Motor IA (Chat):** Llama 3.3 70B (`llama-3.3-70b-versatile`) — Groq (gratuito)

---

## 2. Stack Tecnológico

| Capa | Tecnología | Motivo |
|------|------------|--------|
| UI | Streamlit >= 1.42 | Rápido de implementar, buen soporte para dashboards financieros |
| Datos de mercado | yfinance >= 1.2 | Gratuito, amplia cobertura global |
| Gráficos | Plotly >= 6.0 | Interactivo, velas nativas, heatmaps |
| IA / Informes + Chat | Groq API — Llama 3.3 70B (groq >= 0.9) | Gratuito, ~300 tok/s, una sola API key para todo |
| Base de datos | SQLite (sqlite3 built-in) | Local, sin dependencias externas |
| PDF | fpdf2 >= 2.7 | Generación de informes descargables |
| Excel | openpyxl >= 3.1 | Exportación de cartera |
| Graficos PDF | matplotlib >= 3.8 | Grafico de barras en apendice PDF |
| Noticias | feedparser >= 6.0 | RSS financiero sin API |
| Analisis numerico | numpy >= 1.26 | Calculos de indicadores tecnicos |
| Config | python-dotenv >= 1.0 | Gestion de API keys segura |

---

## 3. Arquitectura de Archivos

```
proyecto agente/
├── app.py                        <- Home publica: ticker tape + briefing diario + modulos
├── PROYECTO.md                   <- Este documento
├── PENDIENTES.md                 <- Tareas abiertas para proximas sesiones
├── requirements.txt
├── Abrir Mercado Insight.bat     <- Lanzador Windows (doble-clic)
├── arrancar.bat                  <- Lanzador alternativo
├── .env                          <- ANTHROPIC_API_KEY + GROQ_API_KEY (no commitear)
├── .env.example                  <- Plantilla de configuracion
│
├── data/
│   └── finagent.db               <- SQLite: todos los datos de la app
│
├── imagenes/
│   ├── 4697877.jpg               <- Foto Wall Street (hero banner)
│   ├── toro alcista.png          <- Imagen sentimiento bullish
│   └── oso bajista.jpg           <- Imagen sentimiento bearish
│
├── pages/                        <- Modulos Streamlit (orden = menu sidebar)
│   ├── 0_Informes.py             <- Generador de informes top-down con IA
│   ├── 1_Mercados.py             <- Precios en tiempo real + velas
│   ├── 2_Mi_Cartera.py           <- Gestion de posiciones + historia + tesis
│   ├── 3_Value_Investing.py      <- DCF + Scorecard + Screener IBEX/S&P500
│   ├── 4_Agente_IA.py            <- Chat con Claude/Groq + memoria SQLite
│   ├── 5_Noticias.py             <- RSS financiero
│   ├── 6_Comparador.py           <- Comparacion de valores lado a lado
│   ├── 7_Simulaciones.py         <- Interes compuesto + Monte Carlo
│   ├── 8_Watchlist.py            <- Watchlist con rangos de precio
│   ├── 9_Login.py                <- Login / Registro (publica)
│   ├── 10_Comunidad.py           <- Foro de analisis con likes
│   ├── 11_Admin.py               <- Panel admin (solo is_admin=1)
│   └── 12_Perfil.py              <- Perfil y estadisticas personales
│
└── services/                     <- Logica de negocio (sin UI)
    ├── db.py                     <- CRUD SQLite completo, migraciones, multi-usuario
    ├── auth.py                   <- Hash PBKDF2-SHA256, login, register, require_auth
    ├── sidebar.py                <- Sidebar con cache de precios (TTL 5 min)
    ├── market.py                 <- yfinance wrapper + Graham + multiplos + DCF
    ├── analysis.py               <- RSI, MACD, medias moviles, retornos
    ├── scoring.py                <- Scorecard Graham/Buffett/Greenblatt (0-10)
    ├── report_data.py            <- Recopilacion datos macro/sectorial/stocks
    ├── report_generator.py       <- Narrativa IA del informe (Anthropic, streaming, PDF)
    └── agent.py                  <- Chat Groq con contexto de cartera + resumen semanal
```

**Regla:** Toda logica de negocio va en `services/`. Las paginas solo orquestan UI.

---

## 4. Base de Datos — Tablas SQLite (`data/finagent.db`)

| Tabla | Proposito | Por usuario |
|-------|-----------|-------------|
| `users` | Autenticacion, roles | — |
| `portfolio` | Posiciones de cartera (ticker, acciones, precio compra, tesis) | Si |
| `portfolio_history` | Snapshots diarios de valor total | Si |
| `chat_sessions` + `chat_messages` | Historial del Agente IA | Si |
| `briefing_history` | Briefing diario (compartido entre todos los usuarios) | No |
| `report_history` | Informes personalizados generados | Si |
| `watchlist` | Lista de seguimiento con rangos de precio | Si |
| `forum_posts` + `forum_likes` | Foro Comunidad | Si |

---

## 5. Autenticacion Multi-usuario

- `users` table: `id`, `username`, `password_hash`, `is_admin`, `created_at`
- Hash: PBKDF2-HMAC-SHA256 (310.000 iteraciones, salt aleatorio de 32 bytes)
- `is_admin=1` -> acceso a `pages/11_Admin.py` + badge en sidebar
- Admin por defecto: `admin` / `admin1234` (configurable via env: `ADMIN_USERNAME`, `ADMIN_PASSWORD`)
- `require_auth()` -> `st.switch_page("pages/9_Login.py")` si no hay sesion
- `require_admin()` -> `st.error + st.stop()` si no es admin
- Home (`app.py`) es PUBLICA — briefing visible sin login

---

## 6. Modulos — Estado Actual (14 modulos, todos completos)

| Modulo | Pagina | Estado |
|--------|--------|--------|
| Home + Briefing diario | app.py | Completo |
| Generador de informes top-down | pages/0_Informes.py | Completo |
| Pantalla de mercado | pages/1_Mercados.py | Completo |
| Mi Cartera (Universo de cobertura) | pages/2_Mi_Cartera.py | Completo |
| Value Investing | pages/3_Value_Investing.py | Completo |
| Agente IA | pages/4_Agente_IA.py | Completo |
| Noticias RSS | pages/5_Noticias.py | Completo |
| Comparador | pages/6_Comparador.py | Completo |
| Simulaciones | pages/7_Simulaciones.py | Completo |
| Watchlist | pages/8_Watchlist.py | Completo |
| Login / Registro | pages/9_Login.py | Completo |
| Comunidad (foro) | pages/10_Comunidad.py | Completo |
| Panel Admin | pages/11_Admin.py | Completo |
| Perfil | pages/12_Perfil.py | Completo |

---

## 7. Decisiones de Diseno

| Decision | Eleccion | Motivo |
|----------|----------|--------|
| Color primario | #0f3460 (azul oscuro) | Aspecto profesional financiero |
| Color acento | #e2b96f (dorado) | Neutralidad, evitar connotaciones buy/sell |
| Positivo | #27ae60 | Estandar financiero |
| Negativo | #e74c3c | Estandar financiero |
| BD | SQLite local | Sin infraestructura, portable |
| Datos | yfinance | Gratuito, sin limites de uso |
| IA Informes | Claude Sonnet 4.6 | Calidad narrativa superior, analisis profesional |
| IA Chat | Groq Llama 3.3 70B | Gratuito, respuesta rapida |
| Analisis tecnico | Calculo propio desde OHLCV | Sin dependencias nativas (ej: TA-Lib) |

---

## 8. Reglas de Contribucion

1. **No mezclar UI y logica** — toda logica de negocio va en `services/`
2. **No APIs de pago** — solo yfinance + Anthropic (informes) + Groq (chat)
3. **Siempre validar tickers** — yfinance puede devolver `{}` sin lanzar excepcion
4. **Paleta de colores** — usar siempre #27ae60, #e74c3c, #0f3460, #e2b96f
5. **Respuestas IA** — siempre en espanol, siempre con disclaimer de "no es asesoramiento regulado"
6. **SQLite** — usar `conn.row_factory = sqlite3.Row` para resultados como diccionarios
7. **yfinance** — siempre usar `get_price(info)` de `services/market.py`
8. **CAGR** — calcular solo para posiciones con >=30 dias para evitar distorsiones
9. **API keys** — `ANTHROPIC_API_KEY` para informes, `GROQ_API_KEY` para chat del agente

---

## 9. Instrucciones de Arranque

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar API keys
cp .env.example .env
# Editar .env y anadir:
#   ANTHROPIC_API_KEY=sk-ant-...
#   GROQ_API_KEY=gsk_...

# Lanzar
streamlit run app.py
# O doble-clic en "Abrir Mercado Insight.bat"
```

---

## 10. Historial de Sesiones

### Sesion 1 — Construccion base
App funcional con modulos base: Mercados, Cartera, Value Investing, Agente IA, Noticias, Comparador, Informes top-down con IA.

### Sesion 2 — Refinamiento y limpieza
Refactor de 0_Informes.py, home rediseñada, PDF mejorado.

### Sesion 3 — Rediseno estilo MyInvestor
Home como dashboard principal con ticker tape animado, buscador central, sidebar personalizado con widget de cartera, cache en session_state.

### Sesion 4 — Calidad de informes + UI Mercados
System prompt reescrito estilo Goldman Sachs, MAX_TOKENS 8000, seccion "Tendencias de Inversion", segunda fila de metricas en Mercados, RSI interactivo.

### Sesion 5 — Fases 4 y 5: Agente IA + Simulaciones
Simulaciones: interes compuesto + Monte Carlo. Agente IA: reescritura completa con memoria SQLite, informe semanal, modo asesor. db.py: tablas chat_sessions + chat_messages.

### Sesion 6 — Sistema multi-usuario completo
Auth con PBKDF2-SHA256, login/registro/logout, require_auth(), admin con panel de gestion. Todas las paginas protegidas con user_id. Watchlist, Comunidad (foro + likes), Admin, Perfil. Home publica con briefing visible sin login.

### Sesion 7 — Auditoria, fixes y mejoras de UX
Correcciones: CAGR minimo 30 dias, guard 52-week range, NaN en medias moviles. requirements.txt completado (anthropic, numpy, openpyxl, matplotlib). Limpieza archivos .tmp. Mejoras en home: indicador de frescura del briefing, dashboard personal con resumen de cartera, onboarding para usuarios nuevos, widget de pregunta rapida al Agente IA. PROYECTO.md actualizado.

### Sesion 8 — Performance + Identidad visual
Paralelizacion con ThreadPoolExecutor: report_data.py (macro 23 tickers, sectorial 11 ETFs, stocks N tickers), load_screener() en Value_Investing.py (45 valores IBEX+SP500). Briefing pasa de ~90s a ~15s; screener de ~45s a ~8s. Identidad visual: dashboard cartera con .dash-card (fondo oscuro, metricas doradas), onboarding con .onboarding-banner + numeracion circular, badge de frescura .briefing-meta con punto verde. Corregido docstring FinAgent -> Mercado Insight en sidebar.py.

### Sesion 9 — Motor IA gratuito + Login 5 estrellas
Migracion completa de Anthropic (de pago) a Groq Llama 3.3 70B (gratuito) para todos los informes. System prompt de informe elevado a nivel institucional con 10 principios de calidad. Temperature=0.30 en agente y report_generator para mayor consistencia. Login rediseñado como landing page de dos columnas: propuesta de valor con 4 features + hint credenciales demo. requirements.txt limpiado (eliminado anthropic, ya no se usa). Toda la app corre con una sola API key gratuita (GROQ_API_KEY).

---

*Ultima actualizacion: Marzo 2026*
