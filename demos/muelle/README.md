# Tiempo de permanencia en una zona de carga

[Ver el video](https://raw.githubusercontent.com/alejandro7489/alejandro7489/main/demos/muelle/Vision-en-el-muelle.mp4)

Una cámara fija observa un camión por carril en una escena simulada. El programa compara cada fotograma con una imagen del muelle vacío, agrupa los píxeles que han cambiado y calcula el centro de cada vehículo. El contador del carril avanza cuando el centro cae dentro de la zona marcada.

## Reproducir

Con Python 3.11 o posterior, desde este directorio, ejecuta en un entorno virtual:

```sh
python -m pip install numpy Pillow opencv-python
python demo_muelle.py salida/muelle.mp4
```

El script genera un MP4 de 21 segundos y una captura PNG. En los primeros 18 segundos analiza 360 fotogramas a 20 fps. Los últimos tres segundos mantienen el resultado en pantalla. La prueba contrasta los tiempos medidos con las trayectorias usadas para crear la escena.

| Carril | Fotogramas dentro | Tiempo |
| --- | ---: | ---: |
| 1 | 161 | 8,05 s |
| 2 | 47 | 2,35 s |
| 3 | 86 | 4,30 s |

La cámara, el fondo y la iluminación son constantes. El conteo por carril supone un vehículo en cada uno. En una grabación real con oclusiones o varios vehículos por carril haría falta asociar detecciones entre fotogramas y medir el error frente a anotaciones manuales.
