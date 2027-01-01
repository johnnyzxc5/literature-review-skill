# Revisión de la literatura

[English](README.md) · [Licencia MIT](LICENSE) · [Contribuir](CONTRIBUTING.md)

Una skill para que tu agente te ayude a revisar la literatura con varios modelos de IA
como lectores: desde un tema todavía vago hasta un conjunto de estudios que puedas
defender. Está pensada para quien empieza un doctorado, escribe el capítulo del estado
del arte o prepara una revisión sistemática o de alcance.

Acompaña todo el camino: comprobar si la pregunta merece la pena, construir y probar la
búsqueda, cribar con dos lectores independientes, conseguir los textos por vías legales,
convertir los PDF en texto, leer en dos pasadas, seguir las citas en los dos sentidos,
extraer los datos con una cita y una página detrás de cada valor, y dibujar quién cita a
quién. Las decisiones son tuyas; los modelos buscan, leen, comparan y llevan las cuentas.

Las instrucciones están en inglés, pero el agente te habla en tu idioma.

## Pídele a tu agente que la instale

Copia esto en un agente que pueda usar archivos y una terminal:

```text
Instala la skill literature-review desde
https://github.com/johnnyzxc5/literature-review-skill.
Copia la carpeta literature-review completa, con sus referencias y programas, en el
directorio de skills de este agente. Conserva cualquier versión que ya tenga.
```

O hazlo a mano, con Python 3.10 o posterior y Git. Para Claude Code:

```sh
git clone https://github.com/johnnyzxc5/literature-review-skill.git
mkdir -p ~/.claude/skills
cp -r literature-review-skill/literature-review ~/.claude/skills/
```

Otros agentes leen las skills de otras carpetas, por ejemplo `~/.agents/skills/`.

## Para empezar

```text
Empiezo un doctorado sobre X y me piden una revisión de la literatura. Tengo cinco
artículos que me gustan, en seeds.txt, y unas cinco semanas. Ayúdame a organizarla.
```

```text
Dos modelos han cribado los mismos 300 resúmenes. Dime cuánto coinciden, qué puedo
descartar ya y ayúdame a resolver el resto.
```

```text
Escribe la sección de métodos de mi revisión a partir de log.md. Di exactamente quién
leyó qué.
```

Para buscar, comprobar tus artículos y seguir las citas se usa
[OpenAlex](https://openalex.org). Sin clave tienes unas cien consultas al día, suficientes
para probarla. Para una revisión de verdad, pide una gratuita y guárdala en la variable
`OPENALEX_API_KEY`.

## Qué hay dentro

| Carpeta | Contenido |
|---|---|
| `literature-review/SKILL.md` | La guía que el agente lee primero |
| `literature-review/references/` | Una hoja por fase, instrucciones para lectores a ciegas, modelos y coste |
| `literature-review/scripts/` | Programas cortos de Python para las partes mecánicas (sin paquetes, salvo PyMuPDF para los PDF) |
| `literature-review/evals/` | Tres casos de prueba de la skill |
| `docs/case-study.md` | La revisión de la que salió: qué funcionó y qué falló |
| `tests/` | Revisiones de juguete con errores puestos a propósito |

Para comprobar los programas:

```sh
python tests/test_toy_review.py
```

## Qué se ha probado y qué no

**Los programas.** 20 pruebas con revisiones de juguete que llevan errores puestos a
propósito, en Windows con Python 3.10 y 3.12. La búsqueda, la comprobación de los artículos
de partida y el seguimiento de citas se probaron además con el OpenAlex real.

**Las instrucciones.** Los tres casos de `literature-review/evals/` se hicieron con la skill y
sin ella, una vez cada uno, con Claude Opus 5.6. Otras sesiones del mismo modelo evaluaron las
respuestas sin saber cuál era cuál.

| Caso | Con la skill | Sin ella | Respuesta que prefirió quien evaluó |
|---|---|---|---|
| Texto de métodos cuando leyeron los modelos | 5 de 5 | 5 de 5 | Con la skill, por poco |
| Dos lectores que no coinciden | 4 de 4 | 4 de 4 | Con la skill, por poco |
| Primera semana de doctorado | 5 de 5 | 5 de 5 | Sin ella al principio; con ella tras los cambios de abajo |

Es decir: un modelo potente ya hace bien estas tareas cortas por su cuenta, y los casos no
demuestran que la skill lo mejore. Sí mostraron qué corregir. En el caso del doctorado, el
plan pedía leer demasiado y daba poco a lo que agarrarse a quien empieza. Se corrigió y se
repitió: una versión intermedia no decía cuándo dejar de seguir citas (4 de 5), y la última
cumplió 5 de 5 y quedó primera. En esa última comparación, con una evaluación más estricta, la
respuesta sin la skill cumplió 4 de 5. Esa última ejecución tuvo clave de OpenAlex y las
anteriores no, y después se añadieron unas pocas frases a la guía. La skill corregida también
gasta más: entre un 10 y un 55 % más de tokens que trabajar sin ella.

**Lo que falta por probar.** Una revisión entera sobre otro tema, que es donde más debería
notarse llevar las cuentas durante semanas; otros agentes además de Claude Code; macOS y
Linux. Los consejos salen de una sola revisión.

## Límites

- Las cifras vienen de una sola revisión, en un solo campo, y están redondeadas porque todavía no se ha publicado. Sirven para planificar, no como reglas.
- Solo está automatizado OpenAlex, para buscar y para las citas. En las bases de pago buscas tú y la skill importa lo que exportes.
- No descarga de las editoriales ni salta controles de acceso.
- Los lectores de IA se equivocan. La skill explica cómo medir esos errores y qué decir de ellos en los métodos.

## Reutilizar

La licencia MIT permite usarla, cambiarla y compartirla, también con fines comerciales,
si conservas el aviso de licencia. No hace falta citar la skill en tu artículo, pero sí
decir qué partes del trabajo hizo un modelo. Se agradecen los avisos de fallos y las
propuestas, sobre todo si vienen de revisiones de otros temas: mira
[CONTRIBUTING.md](CONTRIBUTING.md).
