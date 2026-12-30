<h1 align="center">agent-blender-sprites</h1>
<p align="center">Tu agente de código escribe una criatura como un script de Python. Blender la renderiza. Sale pixel art animado, con mapas de normales para tus luces.</p>
<p align="center"><a href="README.md">English</a> · <a href="#criaturas">Criaturas</a> · <a href="#ambientes">Ambientes</a> · <a href="#cómo-funciona">Cómo funciona</a> · <a href="#pruébalo">Pruébalo</a> · <a href="#con-un-agente">Con un agente</a> · <a href="skills/blender-sprites/SKILL.md">La skill</a></p>

https://github.com/user-attachments/assets/a46e6f94-6b0d-4577-a4c6-8480f0fb1417

**Nadie pintó un solo píxel de esto.** Cada criatura y cada ambiente es un archivo de texto de 90 a 740 líneas. Sin modelos de imágenes, sin llaves, sin paquetes de arte: Blender, Python y un agente que sepa escribir código.

## Criaturas

Seis grandes, de hasta 680 píxeles de ancho con sus efectos, y tres pequeñas para aprender. Todas están en el repo y puedes usarlas.

| | |
|---|---|
| ![El dragón respira, echa fuego y vuela](media/dragon.webp) | ![El jinete galopa, se alza y barre con su alabarda](media/horseman.webp) |
| **[El dragón](examples/dragon.py)** · el fuego le sube por el cuello antes de salir | **[El jinete hueco](examples/horseman.py)** · caballo y jinete son un solo esqueleto |
| ![La madre de la nidada camina, golpea, escupe y grita](media/broodmother.webp) | ![El rey de huesos espera, camina, golpea y llama a los muertos](media/bone_king.webp) |
| **[La madre de la nidada](examples/broodmother.py)** · ocho patas que encuentran el suelo solas | **[El rey de huesos](examples/bone_king.py)** · capa rota, estela de luz y fantasmas |
| ![El coloso espera, camina y rompe el suelo](media/colossus.webp) | ![El duelista corre, rueda, bloquea y corta tres veces](media/duelist.webp) |
| **[El coloso](examples/colossus.py)** · piedra agrietada, musgo y cristales que salen del suelo | **[El duelista](examples/duelist.py)** · nueve movimientos guiados por la bufanda |

## Ambientes

Un ambiente se escribe igual que una criatura: cada capa cuelga de un hueso, y así el agua cae, las banderas ondean y los engranes giran con las mismas pocas líneas.

| | |
|---|---|
| ![Una catedral en ruinas con un rosetón](media/cathedral.webp) | ![Una cueva de cristales con cascada y un rostro de piedra](media/grotto.webp) |
| [`cathedral.py`](examples/places/cathedral.py) | [`grotto.py`](examples/places/grotto.py) |
| ![Murallas al atardecer](media/ramparts.webp) | ![Una fundición dentro de un volcán](media/foundry.webp) |
| [`ramparts.py`](examples/places/ramparts.py) | [`foundry.py`](examples/places/foundry.py) |

## Iluminado por tu juego

![Una lámpara da la vuelta al dragón y cada escama responde](media/lit.webp)

Cada hoja trae su mapa de normales en las mismas posiciones, así que las antorchas, los hechizos y los rayos iluminan al sprite desde donde están. [`scene.py`](skills/blender-sprites/scripts/scene.py)
te lo enseña antes de tener juego: pone criaturas en un ambiente y las ilumina. Con eso se hizo el video de arriba.

## Cómo funciona

![El dragón se arma pieza por pieza en Blender, da una vuelta y se convierte en pixel art](media/turn.webp)

1. **Piezas sobre huesos.** Un cuerpo son entre 50 y 2,000 sólidos sencillos: esferas, extremidades, mechones, placas, tela. Cada uno cuelga de un hueso y pertenece a un grupo.
2. **Tonos planos.** No hay lámparas. El ángulo entre la cara y la luz elige un color de una rampa de cuatro a seis, así que no puede aparecer nada fuera de la paleta.
3. **Las texturas mueven la frontera entre dos tonos**: escamas, grietas, rayones, veta, golpes. Dan detalle sin agregar colores.
4. **Un tono por píxel.** El render es seis veces más grande. Cada píxel es de la pieza que más lo cubre y toma su tono más frecuente. Los colores nunca se mezclan.
5. **Bordes en lugar de contorno.** Donde un grupo tapa a otro, el de atrás se oscurece un tono en la orilla.

![Un zorro corre cuatro veces: en piezas de colores, en tonos planos, en píxeles y con bordes más oscuros entre sus partes](media/stages.webp)

**Las poses dicen dónde están las cosas, no cuánto gira cada articulación.** «Los pies aquí, la mano allá, la lanza hacia arriba»: los codos y las rodillas se calculan. Las capas, bufandas y
colas ni siquiera se posan: son cadenas que caen y llegan tarde, tick por tick, y por eso sirven para cualquier movimiento. **Los efectos también son piezas**, así que el fuego, las chispas y los
rayos comparten la paleta y nunca se despegan de la mano que los lanza.

### La idea no es nueva

*Dead Cells* hizo así a sus personajes: modelos 3D sencillos, renderizados muy pequeños y sin antialiasing, animados de pose a pose y exportados con un mapa de normales para un shader de tonos planos.
Su artista, Thomas Vasseur, [contó cómo lo hacían](https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-) y vale mucho la pena leerlo.
La diferencia aquí: el modelo no se hace a mano en un programa 3D, se escribe como texto, así que un agente puede crearlo, cambiarlo y leer qué cambió. No tenemos relación con el juego ni con sus autores.

## Pruébalo

Necesitas [Blender](https://www.blender.org) 5.2 y Python 3.10 o posterior con `numpy` y `pillow`. Nada más: ni tarjeta gráfica, ni llaves, ni servicios.

```bash
git clone https://github.com/BoldRobb/agent-blender-sprites && cd agent-blender-sprites
pip install numpy pillow
./build.sh fox        # unos 10 s; ./build.sh solo hace todo, unos 20 minutos
python skills/blender-sprites/scripts/scene.py examples/sprites/dragon lit.webp --clip fire --place examples/sprites/cathedral
```

Usa `BLENDER=/ruta/a/blender` si no está en tu PATH. En Windows, córrelo en Git Bash. Los sprites quedan en `examples/sprites` y una vista animada en `media`.

Para empezar, tres pequeñas: [`lamplighter.py`](examples/lamplighter.py) (dos piernas, capa, un farol en un gancho), [`fox.py`](examples/fox.py) (cuatro patas, pelo, un galope) y
[`bellfish.py`](examples/bellfish.py) (tentáculos que se colocan por la punta).

![El farolero espera, camina y golpea](media/lamplighter.webp)
![El zorro espera, corre y salta](media/fox.webp)
![La medusa flota y lanza un latigazo](media/bellfish.webp)

Obtienes una hoja y un mapa de normales por animación, un `.json` con regiones, márgenes y tiempos para cualquier motor, y un `SpriteFrames` de Godot, que cargamos en la 4.7.2.

## Con un agente

[`skills/blender-sprites`](skills/blender-sprites) es una skill con las herramientas adentro: copia la carpeta a donde tu agente guarda las suyas (`~/.claude/skills` en Claude Code) y pídele una criatura.
El jinete, la madre de la nidada, el duelista y los ambientes salieron exactamente así: un párrafo de idea, la skill y un agente que revisa sus propias imágenes.

```text
Usa blender-sprites. Un tejón herrero, robusto, con un martillo tan largo como él, para un juego de acción de vista lateral: quieto,
caminando y un golpe pesado. Enséñame el cuadro de reposo ampliado antes de animar nada.
```

| Las guías (en inglés) | |
|---|---|
| [Modelado](skills/blender-sprites/references/modelling.md) | qué pieza para qué, grupos, pesos, rampas, texturas |
| [Poses](skills/blender-sprites/references/posing.md) | posturas, caminatas, golpes, cadenas, tentáculos |
| [Efectos](skills/blender-sprites/references/effects.md) | destellos, chispas, rayos, humo, estelas |
| [Ambientes](skills/blender-sprites/references/places.md) | capas, luz y espacio para quien vive ahí |
| [Cosas pintadas](skills/blender-sprites/references/scenery.md) | para muchos objetos pequeños: pintar una hoja y recortarla |

## De dónde sale

Lo hicimos para nuestro propio juego de acción: dos bestias jugables con diez formas cada una, enemigos y jefes. **Son 6,462 cuadros en 102 juegos de sprites** y nadie pintó ninguno. Una forma
jugable completa tiene 24 animaciones; cambias una garra, lo vuelves a correr y la tienen todas.

![Trece criaturas de nuestro juego en fila, respirando o caminando](media/cast.webp)

A la izquierda, lo que pintó un modelo de imágenes con nuestra descripción; a la derecha, lo que hace el script, en movimiento:

![Un lobo con una trampa por mandíbula y otro con dos lobos de espíritu en el lomo](media/concept-1.webp)
![Un lobo que carga la puerta de su celda y otro de ocho patas](media/concept-2.webp)

| | |
|---|---|
| ![Pelea contra una caldera con piernas](media/game-boiler.webp) | ![Pelea frente a una luna enorme](media/game-moon.webp) |

## Lo que salió mal

- **Todo parecía hecho de globos** hasta que los tonos tuvieron textura y el metal tuvo pocas caras planas. A este tamaño, lo redondo y liso es el enemigo.
- **Sin contorno, las partes se funden.** Lo que deba distinguirse necesita su propio grupo; el borde oscuro hace el resto.
- **Lo pequeño desaparece.** Un ojo cubre menos de un píxel que la cabeza que lo rodea, y pierde. Necesita un peso para ganarle.
- **Los efectos tapaban las poses.** Si un golpe no se entiende sin su estela, la estela no lo salva.
- **Un hueso estirado estira a sus hijos**, y ellos a los suyos. Los tentáculos quedaban como hilos. Aquí los huesos no heredan el tamaño.
- **Un modelo de imágenes no puede animar esto.** Si le pides el cuadro siguiente, cambia la hebilla, las garras o el número de la placa.

**Cuándo conviene pintar:** para un solo héroe con pocos movimientos, los cuadros pintados se ven más ricos, y [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) enseña
hasta dónde se llega. Los scripts ganan cuando hay muchos movimientos, muchas variantes o un diseño que cambia seguido.

## Límites

- Solo vista lateral. La criatura mira a la derecha y el juego la refleja (e invierte el canal rojo del mapa de normales).
- Probado con Blender 5.2 en Windows. Los mapas de normales se probaron en `scene.py`, todavía no en un motor.
- Las criaturas de nuestro juego se hicieron con la versión de la que salieron estas herramientas, que está en español.
- Nadie más lo ha usado todavía. [Cuéntanos](https://github.com/BoldRobb/agent-blender-sprites/issues) qué falla; puedes escribir en español.

## Licencia

Las herramientas, las guías y todo lo de `examples/` con sus sprites son libres bajo la [licencia MIT](LICENSE).

**El arte de nuestro juego no lo es.** `cast`, `concept-*` y `game-*` en `media/` están aquí como resultados. Todos los derechos reservados:
no los uses en tu trabajo ni para entrenar modelos. Los conceptos se pintaron con el modelo de imágenes de OpenAI y nosotros los elegimos, recortamos y retrabajamos.
