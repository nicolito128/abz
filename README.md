# ABZ

ABZ es una utilidad de línea de comandos escrita en Python que permite comprimir y descomprimir archivos. Su diseño admite intercambiar el algoritmo de compresión (códec) utilizado, de modo que sea posible incorporar nuevos métodos sin modificar el resto de la herramienta.

## Requisitos

* Python 3.13 o superior

## Instalación

Clone el repositorio e ingrese al directorio del proyecto:

```bash
git clone https://github.com/nicolito128/abz
cd abz
```

No se requieren dependencias adicionales.

## Uso

Para ver la ayuda del programa, ejecute en su terminal:

```bash
./abz -h
```

```text
usage: abz [-h] -codec {wordmap,lzw} [-i FILE] [-o FILE] [-d]

ABZ: compresor de archivos

options:
  -h, --help        show this help message and exit
  -codec {wordmap,lzw}
                    algoritmo a utilizar
  -i FILE           archivo de entrada (si se omite, lee la entrada estándar)
  -o FILE           archivo de salida (si se omite, imprime en consola)
  -d                decodificar en lugar de codificar
```

En Windows, invoque directamente al intérprete de Python:

```bash
python abz -h
```

### Opciones

| Opción | Descripción |
|--------|-------------|
| `-codec` | Algoritmo a utilizar. Disponibles: `wordmap` y `lzw`. |
| `-i FILE` | Archivo de entrada. Si se omite, lee la entrada estándar. |
| `-o FILE` | Archivo de salida. Si se omite, el resultado se imprime en la consola. |
| `-d` | Decodifica el archivo de entrada en lugar de codificarlo. |

### Ejemplo: codificar

```bash
./abz -codec wordmap -i tmp/example.txt -o tmp/example.abz
```

### Ejemplo: decodificar

```bash
./abz -codec wordmap -d -i tmp/example.abz
```

Para guardar el resultado en un archivo en lugar de mostrarlo en la consola, agregue la opción `-o`:

```bash
./abz -codec wordmap -d -i tmp/example.abz -o tmp/example.txt
```

## Diagrama de clases

El proyecto se divide en dos paquetes: `ioz` define la entrada y salida de bytes, y `codecz` los algoritmos de compresión, que solo dependen de las interfaces `Reader` y `Writer`.

![Diagrama de clases de ABZ](docs/diagrama-clases.svg)

| En el diagrama | Significa |
|----------------|-----------|
| Línea continua con triángulo | Una interfaz hereda de otra |
| Línea punteada con triángulo | Una clase implementa una interfaz |
| Línea punteada con punta abierta | Dependencia entre partes del proyecto |
| `+` / `-` | Miembro público / privado |

La imagen se genera con [Graphviz](https://graphviz.org) a partir de `docs/diagrama-clases.dot`:

```bash
dot -Tsvg docs/diagrama-clases.dot -o docs/diagrama-clases.svg
```

## Aviso

Este software se entrega sin garantía de ningún tipo. Su finalidad es servir como código de ejemplo para la asignatura "*Programación Orientada a Objetos*" del IES6017.
