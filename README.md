DJ Mixer - Dante Scarpin, TP2

Problema: Se tiene una gran cantidad de canciones las cuales se necesitan filtrar y organizar.

Público objetivo: DJ de una fiesta o productor musical.

Solución: 	Crear un programa que facilite el acceso a las canciones y permita seleccionar segun varios filtros.

Resultado: El programa permitirá organizar canciones por género, duración, BPM (beats per minute), artista y demás.
	Tambien el programa verifica por el codigo ISRC de cada canción si esta es única o hay algún duplicado.
	Se limpian canciones con datos inválidos o nulos.

Alcance: El programa está destinado a poder manejar estas funciones básicas, sumando otras como separar canciones que no pueden ser categorizadas (ya sea por datos incompletos o erróneos) y crear un setlist automático con las caracteristicas que el usuario pida (limite de tiempo, BPM, género, etc). Esta version no incluye interfaz y todo el programa corre sobre la propia terminal.


Documentación de los datos:
	- Procedencia y licencia: La canciones se presentan en un JSON Y CSV inicial simulado
	- Unidad de análisis: Cada fila/objeto representa una pista musical.
	- Variables y unidades: isrc (código único de cada cancion), titulo, artista, genero, bpm (pulsaciones por minuto como numero entero), duracion (formato mm:ss)
	- Limitaciones: Muestra sintética de 60 pistas con errores simulados y sin enlaces a archivos de audio
