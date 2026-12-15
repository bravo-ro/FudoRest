# Bitácora de uso de IA — FudoRest (Hito 4)

| Dato | Detalle |
| :--- | :--- |
| Asistente | Claude |
| Material entregado como contexto | Repositorio FudoRest, Guía oficial del Hito 4, rúbrica de evaluación y el README del frontend (contrato JSON) |
| Forma de uso | Verificación de código  y pruebas. |

## Prompt 1 — Verificación de los serializers

**R:** Actúa como un desarrollador back-end con experiencia probando APIs hechas con Django REST Framework.

**T:** Ayúdame a armar verificaciones en la shell de Django para comprobar que mis serializers cumplen el
contrato JSON del frontend y las validaciones de negocio, sin guardar nada en la base de datos.

**C:** Tienes acceso a los archivos del proyecto FudoRest, a la guía del Hito 4 y al README del frontend con el
contrato JSON. Las validaciones son las que pide la guía: precio mayor a cero y códigos que no terminen en
`-TST`.

**F:** Dame bloques de código listos para pegar en `python manage.py shell` y, para cada uno, lo que debería ver.

**Resultado y salida esperada:**

Ejecutar `manage.py check` no debe reportar problemas, y luego una serie de bloques para la shell.
Los primeros revisan cómo quedan armados los serializers y qué JSON entregan. Salida esperada:

- Campos generados acordes al contrato: `id` de solo lectura, `codigo` único, `precio` numérico con
  2 decimales, `imagen` opcional, `categoria` como id y `categoria_nombre` de solo lectura.
- URLs de imagen relativas si el serializer no recibe el `request`, y absolutas si lo recibe.
- JSON de un plato con el precio como número (no como texto), la imagen con URL absoluta y la categoría con su
  id y su nombre.

Para las validaciones se definen casos de prueba que no se guardan en la base:

| Caso de prueba | Salida esperada |
| :--- | :--- |
| Código terminado en `-TST` y precio 0 | Inválido, con los dos errores a la vez |
| Código terminado en `-tst` (minúsculas) | También se rechaza |
| Código que ya existe | Error de unicidad |
| Precio negativo y categoría inexistente | Error en ambos campos |
| Precio con 3 decimales | DRF lo rechaza antes de llegar a `validate_precio` |
| Datos como texto (como llegan cuando hay foto) | Válido; convierte precio, categoría y booleans |
| Edición parcial con solo `disponible` | Válida; solo se valida ese campo |

Se incluye además una medición del problema N+1: serializar los 9 platos debe hacer 10 consultas sin
`select_related` y solo 1 con él. Como cierre, `git status` debe mostrar solo `serializers.py` como nuevo, lo
que confirma que la shell no escribió en la base.

## Prompt 2 — Verificación de los endpoints de lectura

**R:** Actúa como tester de APIs REST hechas con Django REST Framework.

**T:** Quiero comprobar que los endpoints de lectura (`/api/restaurante/`, `/api/categorias/` y `/api/platos/`)
funcionan bien.

**C:** Tienes acceso a los archivos del proyecto y al README del frontend. Todavía no configuro la autenticación
JWT. El frontend espera el restaurante como un objeto y las listas como arrays sin paginación.

**F:** Verificaciones en la shell (sin tocar la base), en la Browsable API, con curl, en Vite y en la pestaña
Network, cada una con lo que debería ver.

**Resultado y salida esperada:**

Ejecutar `manage.py check` y, en la shell, se imprime el SQL de los querysets y las rutas del router.
Salida esperada: categorías filtradas por `activa` y ordenadas, platos con su categoría en la misma consulta
mediante un JOIN, y un router que genera la lista y el detalle de platos y categorías, más la raíz `api/`.

Luego se hacen requests de prueba con `APIClient`, sin levantar el servidor:

| Request | Salida esperada |
| :--- | :--- |
| GET de platos | 200 con 9 platos en una sola consulta e imágenes con URL absoluta |
| GET del restaurante | Un objeto, no una lista |
| GET de un plato inexistente | 404 |
| POST anónimo a platos | 403, porque todavía no está JWT (con JWT pasa a 401) |
| POST a categorías | 405, porque es de solo lectura |

En la Browsable API debe verse la raíz con los recursos, el restaurante como objeto y las listas como arrays,
con solo GET, HEAD y OPTIONS permitidos. Con curl, la respuesta esperada es un 200 con JSON.

En Vite no debe aparecer el banner de error: la cabecera del local completa, los filtros por categoría
funcionando y las tarjetas con foto, precio y código. En Network deben verse los 3 GET con 200, la cabecera
CORS para `localhost:5173`, ningún preflight y las imágenes servidas desde `/media/`.

## Prompt 3 — Verificación de JWT y mutaciones protegidas · Seguridad

**R:** Actúa como especialista en seguridad de APIs REST con DRF y SimpleJWT.

**T:** Ayúdame a verificar la autenticación JWT y las operaciones de cocina sobre los platos: obtener y renovar
tokens, que se rechace con 401 lo que corresponde, las validaciones con 400, y que crear, editar y borrar
respondan 201, 200 y 204 (y que al borrar también se elimine la foto). Quiero probarlo con curl y desde el
frontend.

**C:** Ya configuré JWT en el proyecto. El frontend solo renueva el token cuando
recibe un 401 y guarda los tokens en `localStorage`. La contraseña no puede quedar en el historial de bash ni en el repositorio.

**F:** Comandos curl con lo que debería ver en cada bloque, y pasos en el navegador con el código HTTP
y lo que hay que observar.

**Resultado y salida esperada:**

Ejecutar `manage.py check` y luego una secuencia de comandos curl que lee la contraseña con `read -s`,
para que no quede en el historial:

| Prueba | Salida esperada |
| :--- | :--- |
| Login correcto | 200 con el par de tokens `access` y `refresh` |
| Leer el payload del access | Se lee sin la clave (está codificado, no cifrado): tipo access, usuario y vigencia de 5 minutos |
| Login incorrecto | 401 con mensaje en español |
| POST sin token, con un token inventado o con el refresh en vez del access | 401 en los tres casos |
| POST con código `-TST` y precio 0 | 400 con ambos errores |
| Crear un plato de prueba | 201 con un id nuevo |
| Marcarlo como agotado (PATCH) | 200 con el plato completo |
| Borrarlo (DELETE) | 204; después, pedir ese id da 404 |
| Renovar el token | 200 con solo un access nuevo |
| GET público sin token y con token inválido | 200 y 401 |

En el frontend (Brave, Network con Preserve log), el login incorrecto debe dar 401 con el mensaje en el modal,
y el correcto 200, con el Modo Cocina activo y los tokens guardados en Local storage. El switch de
disponibilidad debe hacer un PATCH 200 con la cabecera `Authorization: Bearer`. Al agregar un plato, un código
`-TST` o un precio 0 deben dar 400 con el mensaje de cada campo, y un plato correcto con foto, 201: se envía
como form-data y la imagen vuelve con URL absoluta. Al eliminar ese plato se espera un 204 y que su foto
desaparezca de `media/platos`.

Prueba del refresh automático: con un access inválido en Local storage, el switch debe hacer 401 → refresh 200 →
reintento 200. Si el access y el refresh son inválidos, debe terminar en 401 → refresh 401, con el aviso de
sesión expirada y el modal de login.


## Prompt 4 — Verificación final del código

**R:** Actúa como tester y ayúdame a preparar mi proyecto para una auditoría de prueba.

**T:** Diseña una verificación final del código que voy a entregar, en dos partes: una prueba de validación de los cambios para la
shell de Django sin escribir en la base de datos y un ensayo en Vite. Indica qué
indicador de la rúbrica respalda cada prueba.

**C:** Tienes acceso a:
- **La rúbrica del Hito 4:** 70 pts, 12 indicadores y el checklist pre-entrega de la página 2.
- **La guía oficial de evaluación:** el flujo desde el frontend y lo que se revisa en Network (códigos 200, 201
  y 204 y cabecera `Authorization`).
- **La presentación del Hito 4:** el checklist de validación en vivo de la diapositiva 9.

**F:** Un bloque para `python manage.py shell` con lo que debería salir en cada línea, y pasos en el navegador con el
código HTTP, lo que se ve y el indicador asociado.

**Resultado y salida esperada:**

En la shell, con `APIClient` y sin escribir en la base, se repiten las pruebas de lectura y de protección con
la configuración final, cada una asociada a su indicador:

| Prueba | Salida esperada | Indicador |
| :--- | :--- | :--- |
| GET de platos | 200 con 9 platos en una sola consulta | #10 |
| GET del restaurante | Un objeto | #10 |
| GET de categorías | Solo las 3 activas | #10 |
| Plato agotado | Sigue no disponible | #10 |
| POST, PATCH y DELETE sin token | 401 con la cabecera `WWW-Authenticate: Bearer` | #6, #11 |
| POST a categorías | 405, porque es de solo lectura | #10 |
| GET con token inválido | 401 | #6 |

En Vite se ensaya el flujo de la auditoría. Si quedó una sesión anterior, conviene pulsar Salir antes de
empezar, para no partir con tokens vencidos:

| Acción | Salida esperada | Indicador |
| :--- | :--- | :--- |
| Recargar la página | 3 GET con 200, logo y fotos desde `/media/`, sin errores de red ni de CORS | #2, #3, #10 |
| Filtrar por categoría | Filtra al instante | #10 |
| Acceso Cocina | Login 200 y Modo Cocina | #5 |
| Switch del plato agotado dos veces | PATCH 200 con `Authorization: Bearer`; el plato queda agotado | #6, #11 |
| Agregar un plato con código `-TST` | 400 con el mensaje del código reservado | #9 |
| Agregar un plato con foto | 201 con la imagen como URL absoluta y el nombre de la categoría | #9, #11 |
| Eliminar ese plato | 204 y su foto se borra de `media/platos` | #11 |
| DELETE con curl sin token | 401; no se borra nada | #6 |

Al terminar, `git restore db.sqlite3` deja la base de datos en su estado anterior.
