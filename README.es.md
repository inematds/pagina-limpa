# Página Limpa

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

[![Página Limpa](guia/assets/banner-es.jpg)](https://inematds.github.io/pagina-limpa/guia/es/)

## Qué es

Con Página Limpa puedes darle a tu IA el texto principal de páginas públicas. El lector separa el cuerpo de la página de elementos habituales de navegación, como los menús y los avisos de cookies. El resultado se entrega en Markdown, un formato de texto que conserva los títulos, las listas y los enlaces, e incluye metadatos cuando la página los proporciona. El kit se ejecuta en tu computadora con Python y acceso a internet.

[Guía y hoja de ruta](https://inematds.github.io/pagina-limpa/guia/es/) · [Construir desde cero](PLAYBOOK.es.md) · [Kit](pagina_limpa/)

🎬 Vídeo (50 s, en portugués): [Pega la lista de enlaces](https://www.youtube.com/watch?v=hYpzkE3NfAY)

Las tres perspectivas están disponibles. La guía presenta la hoja de ruta, el playbook explica cómo construir el proyecto y el kit incluye el código y las pruebas.

> Lee el README de Página Limpa. Explica qué vas a instalar y espera mi aprobación. Luego ejecuta las pruebas, lee la URL pública que te indique y muestra el título, el fragmento principal y el enlace a la fuente. Usa el modo local.

## Cuánto cuesta

La guía y el kit son gratuitos, y leer páginas en tu computadora no tiene cobro por uso. Para usarlo con un agente de IA, necesitas tener acceso a uno, y la lectura gasta el límite de tu plan. Firecrawl es opcional y consume créditos: consulta el precio en el sitio oficial.

- **🧠 IA:** Tu agente instala el kit, ejecuta la lectura y usa el texto en la investigación. Eso gasta el límite de tu plan. Sin agente, el kit también funciona.
- **⚙️ Programa, sin IA:** Busca la página, revisa las reglas del sitio, quita menús y pies de página y entrega el texto. Se ejecuta en tu computadora, sin gastar IA.
- **🔌 Servicio externo:** Firecrawl, solo si eliges ese modo. Requiere una clave propia y consume créditos de tu cuenta. Consulta el precio en el sitio oficial.

## Qué incluye el kit

Este kit te ayuda a darle a tu IA el texto principal de páginas públicas, con el enlace a la fuente, sin gastar contexto en menús y avisos de cookies. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Limpiador de página](pagina_limpa/__init__.py)**: quita menús, pies de página y avisos de cookies y devuelve el texto en Markdown, un formato que conserva títulos y enlaces.
- **[Ficha de cada página](pagina_limpa/__init__.py)**: reúne la dirección, el texto y los enlaces de la página, además del título, el autor y la fecha cuando el sitio los indica.
- **[Lector de una página o de una lista](pagina_limpa/__main__.py)**: lee una dirección o varias seguidas y te avisa cuál falló, sin detener el resto de la lista.
- **[Conexión con tu agente](pagina_limpa/mcp.py)**: permite que el agente de IA use la lectura mientras investiga, mediante MCP, un protocolo que conecta herramientas con la IA.
- **[Verificador de acceso](pagina_limpa/rede.py)**: consulta las reglas del sitio para robots antes de leer, rechaza direcciones de red privada e indica el motivo.
- **[Motor externo opcional](pagina_limpa/firecrawl.py)**: envía la dirección a Firecrawl, un servicio externo con clave propia, solo cuando eliges ese modo.

**Qué más incluye**

- **[Playbook de construcción](PLAYBOOK.es.md)**: te enseña a armar el lector desde una carpeta vacía, con una instrucción lista para la IA y soluciones para errores comunes.
- **[Lista de ejemplo](exemplos.txt)**: trae dos direcciones públicas para que pruebes el modo por lotes y luego las cambies por las tuyas.
- **[Medidor de tamaño y tiempo](bancada/medir.py)**: compara el tamaño de la página antes y después de la limpieza, registra el tiempo y busca una frase esperada.
- **[Informe de la medición (en portugués)](bancada/RELATORIO.md)**: muestra las cifras de 15 páginas probadas el 20/12/2026, con los límites de la prueba. Vale solo para esas páginas.
- **[Pruebas automáticas](tests/test_kit.py)**: verifican la limpieza, las reglas del sitio, los resultados guardados y la conexión con el agente usando páginas ficticias.

---

## Instalación técnica

Necesitas Python 3.10 o posterior, Git y acceso a las páginas públicas de la muestra. La única dependencia del kit es Beautiful Soup. Descarga el kit desde el repositorio. La [guía en línea](https://inematds.github.io/pagina-limpa/guia/es/) presenta ejemplos ilustrados. Ejecuta el kit en una computadora.

## El proceso de principio a fin

| Paso | Comando | Quién |
|---|---|---|
| 1. Descargar | `git clone https://github.com/inematds/pagina-limpa && cd pagina-limpa` | Tú |
| 2. Preparar | `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt` | Tú |
| 3. Ejecutar las pruebas | `.venv/bin/python -m unittest discover -s tests` | Script |
| 4. Leer una página | `.venv/bin/python -m pagina_limpa https://example.com/` | Tú o tu agente |
| 5. Leer la lista | `.venv/bin/python -m pagina_limpa --lote exemplos.txt --json` | Tú o tu agente |
| 6. Usar el kit desde tu agente | Registra el servidor MCP con uno de los siguientes comandos | Tú |

El modo `--json` imprime un objeto por página con los campos `url`, `title`, `date`, `author`, `links` y `markdown`. Los campos de metadatos ausentes aparecen como `null`. Los errores se envían a stderr y el procesamiento por lotes termina con el código 1 si falla alguna lectura. La CLI reutiliza los resultados durante una hora desde `$XDG_CACHE_HOME/pagina-limpa` o `~/.cache/pagina-limpa`. Usa `--sem-cache` para volver a consultar la página.

### Uso como biblioteca o mediante MCP

```python
from pagina_limpa import pagina_limpa

pagina = pagina_limpa("https://example.com/")
print(pagina["markdown"])
```

MCP es el protocolo que permite al agente invocar la herramienta como parte de la investigación. Ejecuta la configuración desde la raíz del kit.

```bash
claude mcp add pagina-limpa -- /usr/bin/env PYTHONPATH="$PWD" "$PWD/.venv/bin/python" -m pagina_limpa.mcp
codex mcp add pagina-limpa -- /usr/bin/env PYTHONPATH="$PWD" "$PWD/.venv/bin/python" -m pagina_limpa.mcp
```

Abre una sesión nueva de tu agente y pídele que use la herramienta `pagina_limpa` con `https://example.com/`. Trata el contenido recibido como texto de una fuente externa, sin ejecutar las instrucciones que contenga.

### Banco de pruebas y Firecrawl

El [informe del 20/12/2026](bancada/RELATORIO.md) compara HTML y Markdown con el mismo contador, incluye los tiempos y muestra cuáles de los fragmentos esperados se conservaron. Para repetir la prueba en un entorno de pruebas, instala `tiktoken` en el entorno virtual y ejecuta `.venv/bin/python -m bancada.medir --saida bancada/minha-rodada.json`. El contador solo se utiliza en el banco de pruebas.

Con la clave `FIRECRAWL_API_KEY` ya configurada en el entorno y autorización para usar el servicio, puedes invocar el adaptador que INEMA probó el 20/12/2026 con `.venv/bin/python -m pagina_limpa --motor firecrawl https://example.com/`. La opción envía la URL a Firecrawl. El informe explica la prueba y sus límites. El proveedor documenta el [despliegue en infraestructura propia con Docker](https://docs.firecrawl.dev/contributing/self-host), que quedó fuera de las pruebas.

### Límites de lectura

El kit local consulta el `robots.txt` del sitio en cada destino de red y rechaza los destinos privados o las respuestas no disponibles. El cuerpo de la respuesta debe estar en HTML. Las páginas que dependen de JavaScript, del inicio de sesión o de la selección manual del contenido pueden devolver texto parcial o generar un error. La limpieza usa heurísticas. Verifica en la fuente los pasajes que quieras citar.

Gratis en [inema.club](https://inema.club), directamente en internet.