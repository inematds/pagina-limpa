# Construye Página Limpa desde cero

Vas a crear un lector de páginas públicas que le entrega a tu IA el texto principal junto con su fuente. El modo local funciona en tu computadora con conexión a internet y sin una cuenta de pago. El 20/12/2026 se verificó el kit en Linux con Python 3.12.

```text
URL pública → reglas del sitio → HTML → selección y limpieza → Markdown y metadatos
                                                ↓
                                          CLI, caché o MCP
```

## Estructura

- `pagina_limpa/rede.py` valida direcciones, consulta las reglas del sitio y aplica un límite al leer el HTML.
- `pagina_limpa/__init__.py` convierte el contenido y mantiene la caché opcional.
- `pagina_limpa/__main__.py` procesa una página o una lista.
- `pagina_limpa/mcp.py` pone la lectura local a disposición del agente.
- `pagina_limpa/firecrawl.py` ofrece un motor externo que se activa de forma explícita.
- `tests/test_kit.py` verifica el contrato con HTML y respuestas controladas.
- `bancada/` reúne las páginas, la herramienta de medición y los resultados reales.

## De la carpeta vacía a la prueba real

1. 🧠 Abre una carpeta vacía. Ejecuta `python3 -m venv .venv` y verifica la versión con `.venv/bin/python -V`. Necesitas Python 3.10 o superior.
2. 🤖 Pega esta solicitud en Codex o Claude Code.

   > Implementa un lector local de páginas públicas en Python. Usa la biblioteca estándar para HTTP y Beautiful Soup para HTML. Separa la consulta de robots.txt del lector y rechaza las URL que apunten fuera de la red pública. Usa la dirección final para resolver los enlaces. Extrae el título, la fecha, el autor y los enlaces en JSON, con un campo en Markdown. Haz pruebas con HTML ficticio que incluya un menú, un banner de cookies, un cuerpo y un pie de página. Agrega una CLI que acepte una lista de URL y mantenga cada error asociado a su dirección.

   Compara los archivos de la estructura anterior con los del kit. Para reproducir la versión publicada, copia `pagina_limpa/`, `tests/`, `exemplos.txt` y `requirements.txt` del repositorio a tu carpeta vacía.
3. ⚙️ Ejecuta `.venv/bin/python -m pip install -r requirements.txt` y `.venv/bin/python -m unittest discover -s tests`. El conjunto de pruebas debe terminar con `OK`.
4. ⚙️ Ejecuta `.venv/bin/python -m pagina_limpa https://example.com/ --sem-cache --json`. Revisa el título y el cuerpo en Markdown. Luego ejecuta `.venv/bin/python -m pagina_limpa --lote exemplos.txt --json` y verifica que haya un objeto por URL.
5. 🤖 Agrega un servidor MCP mediante el archivo `pagina_limpa/mcp.py`. Pídele al agente que implemente mensajes JSON-RPC por stdin/stdout, negocie la versión y exponga una sola herramienta que reciba `url`. Aplica la configuración del README. Revisa la lista de herramientas del agente y úsala para leer example.com. El conjunto de pruebas verifica el protocolo sin necesidad de conectar un cliente.
6. ⚙️ Haz la comparación con tu propia lista. Instala `tiktoken` en el entorno virtual, edita la copia de `bancada/paginas.json` y ejecuta `.venv/bin/python -m bancada.medir --saida bancada/minha-rodada.json`. En cada resultado verás la URL, el tiempo, la cantidad de tokens y si aparece el fragmento. Usa una frase del cuerpo que hayas verificado en la fuente antes de medir.
7. 🧠 Si tienes autorización para usar Firecrawl, configura la clave solo en el entorno. Ejecuta el modo explícito del README o agrega `--firecrawl` a la prueba comparativa. Revisa el saldo y la salida, incluidos los errores. El kit local sigue disponible si el límite de solicitudes impide la comparación.

## Operación y monitoreo

El kit se ejecuta bajo demanda. Redirige la salida JSON y stderr a archivos distintos si necesitas guardar los resultados de un lote. Para interrumpir una recolección iniciada en la terminal, usa Ctrl+C. Con la configuración predeterminada de la caché, la lectura más reciente se conserva durante una hora.

## Si algo falla

- `robots.txt` rechaza una página. Registra el rechazo y elige otra fuente permitida.
- El sitio solo devuelve la estructura visual. Comprueba la diferencia en la página original y marca la respuesta como parcial.
- Firecrawl responde con un 429. Interrumpe el lote externo y consulta tu límite. En la prueba comparativa, una ventana posterior permitió retomar solo las direcciones pendientes.
- La frase esperada no apareció en ninguno de los dos motores. Abre la fuente para determinar si la página cambió o si la frase se perdió durante la extracción.

Adapta la selección del cuerpo a un tipo de página a la vez y conserva ejemplos para las pruebas de regresión antes de conectar el lector al agente.