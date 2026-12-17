
# Tarea A y tarea B: cada una es una cadena chiquita
sentimiento = prompt_sentimiento | modelo | parser # "negativo"→
tema = prompt_tema | modelo | parser # "demora en soporte"→
# PASO 1: las dos A LA VEZ (como asyncio.gather) un diccionario→
analisis = RunnableParallel(sentimiento=sentimiento, tema=tema)
# PASO 2: el ticket usa los dos resultados ({sentimiento} y {tema})
ticket = ChatPromptTemplate.from_template( 
"Sentimiento: {sentimiento}. Tema: {tema}. Escribí un ticket de una línea."
) | modelo | parser
cadena = analisis | ticket
await cadena.ainvoke({"resena": "Hace 3 días que nadie responde mi reclamo."})
# Paso 1 {'sentimiento': 'negativo', 'tema': 'demora en soporte'}→
# Paso 2 URGENTE: cliente espera respuesta a su reclamo hace 3 días.→