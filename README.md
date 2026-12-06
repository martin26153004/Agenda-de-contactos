# Agenda de contactos con archivo binario

## Descripción
Programa de consola en Python para guardar contactos en `contactos.dat` usando registros binarios de tamaño fijo. Permite agregar, listar, buscar, modificar, eliminar lógicamente y consultar estadísticas. No requiere bibliotecas externas.

## Requisitos y ejecución
- Python 3.9 o posterior.
- Abrir la carpeta del proyecto en Visual Studio Code.
- Abrir **Terminal > Nueva terminal**.
- Ejecutar `python agenda.py` (o `python3 agenda.py` según el sistema).
- Seleccionar una opción del menú del 1 al 7.

El archivo `contactos.dat` se crea automáticamente al agregar el primer contacto y queda en la carpeta desde la que se ejecuta el programa. Para conservar los contactos, no borre este archivo.

## Opciones del menú
1. **Agregar:** solicita nombre, teléfono y edad; asigna un ID consecutivo empezando en 0 y escribe al final.
2. **Listar:** lee todos los registros desde el inicio y muestra solo los activos.
3. **Buscar:** pide ID y accede directamente a su posición con `seek(id * 43)`.
4. **Modificar teléfono:** encuentra el registro por ID y reescribe sus 43 bytes en la misma posición.
5. **Eliminar:** marca el registro con edad `-1`, sin borrarlo físicamente ni cambiar los IDs.
6. **Estadísticas:** muestra tamaño en bytes, registros totales, activos y eliminados.
7. **Salir:** termina el programa.

## Estructura del registro
`struct` usa el formato `=i20s15si` (los campos solicitados `i20s15si` con prefijo `=` para impedir bytes de alineación):

| Campo | Tipo | Bytes |
|---|---|---:|
| ID | entero `i` | 4 |
| Nombre | `20s` | 20 |
| Teléfono | `15s` | 15 |
| Edad | entero `i` | 4 |
| **Total** | | **43** |

Los textos se codifican en UTF-8, se rellenan con `ljust(..., b'\x00')` y se recuperan con `rstrip(b'\x00')`. El tamaño máximo se mide en **bytes**, no en caracteres. El campo `activo` de la clase `Contacto` se deriva de `edad != -1` y no agrega bytes al archivo.

**Nota técnica:** `struct.calcsize("i20s15si")` puede devolver **44** bytes por alineación nativa. El prefijo `=` elimina esa alineación y asegura **43 bytes** sin cambiar los campos. El orden de bytes sigue siendo el nativo de la máquina.

## Acceso secuencial y aleatorio
- **Secuencial:** `open(..., 'a+b')` para añadir al final; `read(43)` repetido para listar.
- **Aleatorio:** `seek(id * tamano_registro)` para localizar, modificar o eliminar un contacto sin recorrer los anteriores.
- **Conteo:** `seek(0, 2)` y `tell() // 43`.

## Validaciones y errores
- Nombre y teléfono obligatorios; máximo 20 y 15 bytes UTF-8 respectivamente.
- Edad entera entre 0 y 130; ID entero no negativo.
- IDs inexistentes o eliminados no se pueden modificar ni eliminar de nuevo.
- Manejo de `FileNotFoundError`, `struct.error`, `ValueError` y `OSError`.
- Detecta archivos cuyo tamaño no es múltiplo de 43 e IDs internos inconsistentes.
- Los registros eliminados **no se reutilizan**: el siguiente ID siempre es el siguiente número de registro.

## Ejemplo rápido
1. Opción 1: nombre `Ana`, teléfono `4491234567`, edad `25` → ID `0`.
2. Opción 1: nombre `Luis`, teléfono `4499876543`, edad `30` → ID `1`.
3. Opción 3, ID `1`: muestra a Luis.
4. Opción 4, ID `1`, nuevo teléfono `4491112233`: actualiza el teléfono.
5. Opción 5, ID `0`: Ana queda eliminada lógicamente.
6. Opción 6: `86 bytes`, `2 registros`, `1 activo`, `1 eliminado`.

## Relación con la rúbrica
| Criterio | Cumplimiento |
|---|---|
| Acceso secuencial | Agrega al final y lista con lecturas consecutivas. |
| Acceso aleatorio | Busca, modifica y elimina usando `seek(id * 43)`. |
| Uso de `struct` | Empaqueta y desempaqueta registros, rellena y limpia nulos. |
| Manejo de errores y menú | Valida entradas e IDs, captura errores y ofrece siete opciones. |

## Archivos
- `agenda.py`: código fuente completo.
- `README.md`: instrucciones y explicación del funcionamiento.
- `contactos.dat`: archivo binario generado durante el uso (no incluido inicialmente).
