# Pre-entregas · IA Engineering (Coderhouse)

Este repositorio contiene todos los ejercicios y pre-entregas solicitados por el instructor Mariano Macias Gandulfo a lo largo del curso de **IA Engineering** de **Coderhouse**, a partir de **diciembre de 2026**.

## Contenido del repositorio

```
pre-entregas/
├── README.md
└── pre-entrega-1/            # Cliente de LLM asíncrono
    ├── schemas.py            # Modelos Pydantic (ChatMessage, GenerationParams, ModelResponse)
    ├── config.py             # Lee el .env con pydantic-settings y protege las keys con SecretStr
    ├── base.py               # Contrato BaseLLMClient con generate() y stream()
    ├── cliente_mock.py       # Cliente falso, gratis
    ├── cliente_openai.py     # AsyncOpenAI
    ├── cliente_anthropic.py  # AsyncAnthropic (system aparte, max_tokens obligatorio)
    ├── fabrica.py            # Factory: elige el cliente y agrega reintentos con backoff
    ├── main.py               # Pregunta "¿Qué es la entropía?" en modo normal y streaming
    ├── demo-clase/           # Ejemplos vistos en clase
    ├── requirements.txt
    ├── .env.example
    ├── .gitignore            # Incluye .env y .venv/
    └── README.md             # Documentación detallada del entregable
```

---

## Pre-entrega 1 · Cliente de LLM asíncrono

Sistema que consulta a **OpenAI**, **Anthropic** o un **mock** (falso, gratuito y sin API key) con el mismo código, en modo normal y en modo streaming. El proveedor se elige desde el `.env`: `main.py` no cambia.

### Requisitos

- Python 3.12 o superior (en Windows, tildar "Add to PATH" al instalarlo).

### Instalación

```powershell
cd pre-entrega-1

# 1. Crear y activar el entorno virtual
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1

# Si PowerShell no deja activar:
# Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear el .env a partir del ejemplo
Copy-Item .env.example .env
```

### Configuración (.env)

```env
LLM_PROVIDER=mock
OPENAI_API_KEY=sk-...
LLM_OPENAI_MODEL=gpt-6-luna
ANTHROPIC_API_KEY=sk-ant-...
LLM_ANTHROPIC_MODEL=claude-haiku-5-5
```

- `LLM_PROVIDER=mock`: no necesita keys, tarda ~0.5 s y hace streaming palabra por palabra. Ideal para probar sin gastar créditos.
- `LLM_PROVIDER=openai`: usa `AsyncOpenAI` con `OPENAI_API_KEY`.
- `LLM_PROVIDER=anthropic`: usa `AsyncAnthropic` con `ANTHROPIC_API_KEY`.

#### Usar OpenRouter (opcional)

`OpenAIClient` acepta `LLM_OPENAI_BASE_URL` para apuntar a cualquier API compatible con OpenAI, como OpenRouter:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-or-v1-...
LLM_OPENAI_BASE_URL=https://openrouter.ai/api/v1
LLM_OPENAI_MODEL=openai/gpt-4o-mini
```

Con OpenRouter usá `LLM_PROVIDER=openai` (no `anthropic`) y el ID del modelo tal como lo nombra OpenRouter (por ejemplo `openai/gpt-4o-mini`, `anthropic/claude-3.5-haiku`).

> Se usan `LLM_OPENAI_MODEL` / `LLM_OPENAI_BASE_URL` en lugar de `OPENAI_MODEL` / `OPENAI_BASE_URL` para evitar colisiones con variables globales del sistema (por ejemplo, las de Ollama).

El `.env` **nunca se sube a GitHub** (está en `.gitignore`).

### Cómo correrlo

```powershell
python main.py
```

Salida esperada (en cualquier proveedor):

```
=== Modo normal ===
[provider] <respuesta completa>

=== Modo streaming ===
<respuesta entregada de a pedazos>
```

Para cambiar de proveedor, editá `LLM_PROVIDER` en el `.env` y volvé a ejecutar `python main.py`. No hace falta tocar el código.

### Cómo cumple los requisitos

- **Abstracción y proveedores:** `BaseLLMClient` define el contrato (`generate` y `stream`) y hay tres implementaciones: `OpenAIClient`, `AnthropicClient` y `MockClient`. `crear_cliente()` en `fabrica.py` es el Factory que lee `settings.llm_provider`.
- **Streaming asíncrono:** `stream()` es un generador asíncrono (`async for` + `yield`). En OpenAI lee `chunk.choices[0].delta.content`; en Anthropic usa `messages.stream()` y `text_stream`; el mock entrega palabra por palabra con `asyncio.sleep(0.1)`.
- **Validación con Pydantic:** `ChatMessage.role` solo acepta `system`, `user` o `assistant` y el contenido no puede ser vacío; `GenerationParams.temperature` se valida entre 0 y 2 y `max_tokens` debe ser mayor que 0. Las keys se guardan como `SecretStr`.
- **Resiliencia y errores:** `generar_con_reintentos()` envuelve cada llamada en `asyncio.timeout(30)`, reintenta hasta 3 veces con backoff exponencial (2 s, 4 s...) ante errores temporales (429, red, timeout, 5xx). Ante un error del proveedor (por ejemplo una API key inválida) imprime el error y devuelve `None` sin caerse. El streaming también captura errores en `main.py`.
- **Sin dependencias síncronas:** se usan `AsyncOpenAI` y `AsyncAnthropic`, y `asyncio.sleep` en lugar de `time.sleep`.

### Verificación rápida

```powershell
python -c "from schemas import GenerationParams; GenerationParams(temperature=3)"
```

Debe lanzar `ValidationError`, demostrando la validación de `temperature` entre 0 y 2.

Prueba con una key mala (por ejemplo `LLM_PROVIDER=openai` y `OPENAI_API_KEY=sk-invalida`): el programa muestra `Error del proveedor: ...` y termina sin traceback.
