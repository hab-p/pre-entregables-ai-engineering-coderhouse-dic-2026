import asyncio

from fabrica import ERRORES_PROVEEDOR, crear_cliente, generar_con_reintentos
from schemas import ChatMessage, GenerationParams


async def main() -> None:
    cliente = crear_cliente()
    mensajes = [
        ChatMessage(role="system", content="Sos un profesor de física."),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    params = GenerationParams(temperature=0.5, max_tokens=200)

    print("=== Modo normal ===")
    respuesta = await generar_con_reintentos(cliente, mensajes, params)

    if respuesta is None:
        print("No se pudo obtener una respuesta. Revisá la configuración y los logs.")
        return

    print(f"[{respuesta.provider}] {respuesta.content}")

    print("\n=== Modo streaming ===")
    try:
        async for pedazo in cliente.stream(mensajes, params):
            print(pedazo, end="", flush=True)
        print()
    except (*ERRORES_PROVEEDOR, TimeoutError) as error:
        print(f"\nError durante el streaming: {error}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except ValueError as error:
        print(f"Error de configuración: {error}")
