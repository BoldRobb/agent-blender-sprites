<h1 align="center">scripted-sprites</h1>
<p align="center">Criaturas escritas en código. Blender las renderiza y sale pixel art animado.</p>
<p align="center"><a href="README.md">English</a> · <a href="#pruébalo">Pruébalo</a> · <a href="#cómo-funciona">Cómo funciona</a> · <a href="#lo-que-salió">Lo que salió</a> · <a href="#lo-que-salió-mal">Lo que salió mal</a> · <a href="skills/scripted-sprites/SKILL.md">Para tu agente</a></p>

https://github.com/user-attachments/assets/a120f600-9786-4591-9588-a498dca8b57d

![Trece criaturas de nuestro juego en fila, respirando o caminando](media/cast.webp)

Así hacemos las criaturas de nuestro juego de acción: dos bestias jugables con diez formas y tres megas cada una, enemigos y jefes. **Son 6,462 cuadros en 102 juegos de sprites, y nadie
pintó ninguno.** Un agente de código escribe un script de Python por criatura, Blender lo renderiza sin abrir ventana y otro script convierte los renders en píxeles.

Cambias un color, una garra o el ángulo de una rodilla, lo vuelves a correr y diez segundos después lo tienen todos los cuadros de la criatura.

## Cómo funciona

![Un zorro corre cuatro veces: en piezas de colores, en tonos planos, en píxeles y con bordes más oscuros entre sus partes](media/stages.webp)

1. **Piezas sobre huesos.** Un cuerpo son entre 50 y 150 sólidos sencillos: esferas, extremidades, mechones, placas, tela. Cada uno cuelga de un hueso y pertenece a un grupo.
2. **Tonos planos.** No hay lámparas. El ángulo entre la cara y la luz elige un color de una rampa de cuatro a seis, así que no puede aparecer nada fuera de la paleta.
3. **Un tono por píxel.** El render es seis veces más grande. Cada píxel es de la pieza que más lo cubre y toma su tono más frecuente. Los colores nunca se mezclan.
4. **Bordes en lugar de contorno.** Donde un grupo tapa a otro, el de atrás se oscurece un tono en la orilla. El brazo y la pierna del lado lejano van un tono más oscuros completos.

**Las poses dicen dónde están las cosas, no cuánto gira cada articulación.** «Los pies aquí, la mano allá, la lanza hacia arriba»: los codos y las rodillas se calculan. Las capas, bufandas
y colas ni siquiera se posan: son cadenas que caen y llegan tarde, tick por tick, y por eso sirven para cualquier movimiento.

![Seis cuadros de un lobo que golpea con la puerta de su celda](media/drawings-wolf.webp)
![Nueve cuadros de un hombre pez que clava un tridente](media/drawings-lancer.webp)

<sub>Dos golpes, cuadro por cuadro. La preparación es lenta, el impacto dura uno o dos ticks y entre ambos casi no hay nada: la velocidad es un hueco.</sub>

## Lo que salió

**Del concepto al sprite.** A la izquierda, lo que pintó un modelo de imágenes con nuestra descripción; a la derecha, lo que hace el script, en movimiento.

![Un lobo con una trampa por mandíbula y otro con dos lobos de espíritu en el lomo](media/concept-1.webp)
![Un lobo que carga la puerta de su celda y otro de ocho patas](media/concept-2.webp)
![Un lobo con el brazo de su antecesor y otro que se abre del cuello al vientre](media/concept-3.webp)

**En el juego**, con sus luces y efectos:

| | |
|---|---|
| ![Pelea contra una caldera con piernas](media/game-boiler.webp) | ![Pelea frente a una luna enorme](media/game-moon.webp) |

| Contado | |
|---|---|
| Criaturas, objetos y efectos con cuadros propios | 102 juegos |
| Cuadros | 6,462: 1,987 del lobo, 2,848 del pez y 1,627 de los demás |
| Una forma jugable completa | 24 animaciones, unos 140 cuadros |
| Un enemigo con 8 animaciones y 42 cuadros | unos 10 s del script a los sprites (Ryzen 7 9700X) |
| Pintado o retocado a mano | nada |

## Pruébalo

Necesitas [Blender](https://www.blender.org) 5.2 y Python 3.10 o posterior con `numpy` y `pillow`. Nada más: ni tarjeta gráfica, ni llaves, ni servicios.

```bash
git clone https://github.com/BoldRobb/scripted-sprites && cd scripted-sprites
pip install numpy pillow
./build.sh            # o: ./build.sh fox
```

Usa `BLENDER=/ruta/a/blender` si no está en tu PATH. En Windows, córrelo en Git Bash. Los sprites quedan en `examples/sprites` y una vista animada en `media`.

| [`lamplighter.py`](examples/lamplighter.py) | [`fox.py`](examples/fox.py) | [`bellfish.py`](examples/bellfish.py) |
|---|---|---|
| dos piernas, capa, un farol en un gancho y una llama que solo sale en un golpe | cuatro patas, pelo que sigue el cuerpo y un galope | sin patas: tentáculos que se colocan por la punta |

![El farolero espera, camina y golpea](media/lamplighter.webp)
![El zorro espera, corre y salta](media/fox.webp)
![La medusa flota y lanza un latigazo](media/bellfish.webp)

Obtienes una hoja por animación, un `.json` con regiones, márgenes y tiempos para cualquier motor, y un `SpriteFrames` de Godot, que cargamos en la 4.7.2.

## Con un agente

Los scripts los escribió un agente de código, y los tuyos también pueden salir así. [`skills/scripted-sprites`](skills/scripted-sprites) es una skill con las herramientas adentro: copia la
carpeta a donde tu agente guarda las suyas (`~/.claude/skills` en Claude Code) y pídele una criatura.

```text
Usa scripted-sprites. Un tejón herrero, robusto, con un martillo tan largo como él, para un juego de acción de vista lateral: quieto,
caminando y un golpe pesado. Enséñame el cuadro de reposo ampliado antes de animar nada.
```

Las guías están en inglés: [modelado](skills/scripted-sprites/references/modelling.md), [poses](skills/scripted-sprites/references/posing.md) y
[escenarios](skills/scripted-sprites/references/scenery.md).

**Los escenarios van aparte.** Lo que nunca se mueve lo pinta un modelo de imágenes en una hoja con fondo transparente. Un script lo recorta, lo lleva a su tamaño y lo empaca.

![Una hoja con 24 objetos pintados y numerados, y los mismos como sprites pequeños](media/scenery.webp)

## Lo que salió mal

- **Todo parecía hecho de globos** hasta que los tonos tuvieron un ruido que sigue el pelo y el metal tuvo pocas caras planas. A este tamaño, lo redondo y liso es el enemigo.
- **Sin contorno, las partes se funden.** Lo que deba distinguirse necesita su propio grupo; el borde oscuro hace el resto.
- **Lo pequeño desaparece.** Un ojo cubre menos de un píxel que la cabeza que lo rodea, y pierde. Necesita un peso para ganarle.
- **El pelo y las manos siguen siendo lo más débil.** Junto a su concepto, al sprite se le nota que está hecho de bultos. Es el precio de tener 24 movimientos que encajan entre sí.
- **Un hueso estirado estira a sus hijos**, y ellos a los suyos. Los tentáculos quedaban como hilos. Aquí los huesos no heredan el tamaño.
- **Un modelo de imágenes no puede animar esto.** Si le pides el cuadro siguiente, cambia la hebilla, las garras o el número de la placa. Solo le pedimos conceptos y cosas que no se mueven.

**Cuándo conviene pintar:** para un solo héroe con pocos movimientos, los cuadros pintados se ven más ricos, y [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) enseña
hasta dónde se llega. Los scripts ganan cuando hay muchos movimientos, muchas variantes o un diseño que cambia seguido.

## Límites

- Solo vista lateral. La criatura mira a la derecha y el juego la refleja.
- Probado de 14 a 170 píxeles de alto, con Blender 5.2 en Windows. Los tres ejemplos se hicieron con las herramientas tal como están aquí; las criaturas del juego, con la versión de la que
  salieron, que está en español. Uno de sus enemigos, hecho con las dos, coincide en al menos el 98.5 % de sus píxeles.
- Nadie más lo ha usado todavía. [Cuéntanos](https://github.com/BoldRobb/scripted-sprites/issues) qué falla; puedes escribir en español.

## Licencia

Las herramientas, las guías y los tres ejemplos con sus sprites son libres bajo la [licencia MIT](LICENSE).

**El arte de nuestro juego no lo es.** `cast`, `concept-*`, `drawings-*`, `game-*` y `scenery` en `media/`, y el video de arriba, están aquí como resultados. Todos los derechos reservados:
no los uses en tu trabajo ni para entrenar modelos. Los conceptos y los escenarios se pintaron con el modelo de imágenes de OpenAI y nosotros los elegimos, recortamos y retrabajamos.
