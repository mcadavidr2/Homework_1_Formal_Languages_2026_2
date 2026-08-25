import sys

lineas = sys.stdin.read().splitlines()
idx = 0


def siguiente_linea():
    global idx
    linea = lineas[idx]
    idx += 1
    return linea


def leer_caso():
    n = int(siguiente_linea())
    simbolos = siguiente_linea().split()
    finales = set(map(int, siguiente_linea().split()))

    delta = {}
    for q in range(n):
        fila = siguiente_linea().split()
        for simbolo, destino in zip(simbolos, fila[1:]):
            delta[(q, simbolo)] = int(destino)

    return n, simbolos, finales, delta


def minimizar(n, simbolos, finales, delta):
    marcados = set()

    # Paso 2: caso base
    for p in range(n):
        for q in range(p + 1, n):
            if (p in finales) != (q in finales):
                marcados.add((p, q))

    # Paso 3: punto fijo
    cambio = True
    while cambio:
        cambio = False
        for p in range(n):
            for q in range(p + 1, n):
                if (p, q) not in marcados:
                    for a in simbolos:
                        dp, dq = delta[(p, a)], delta[(q, a)]
                        if dp != dq and (min(dp, dq), max(dp, dq)) in marcados:
                            marcados.add((p, q))
                            cambio = True
                            break

    # Paso 4: pares NO marcados = equivalentes
    equivalentes = []
    for p in range(n):
        for q in range(p + 1, n):
            if (p, q) not in marcados:
                equivalentes.append((p, q))

    return equivalentes


def colapsar(n, simbolos, finales, delta, equivalentes):
    """Construye el automata minimizado M/approx colapsando estados equivalentes.

    Usa union-find (disjoint set union) para agrupar estados que estan,
    directa o transitivamente, marcados como equivalentes.
    """
    padre = list(range(n))

    def encontrar(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    def unir(x, y):
        rx, ry = encontrar(x), encontrar(y)
        if rx != ry:
            padre[max(rx, ry)] = min(rx, ry)

    for p, q in equivalentes:
        unir(p, q)

    # Renombrar cada clase representante a un id consecutivo 0..k-1,
    # en el mismo orden en que aparecen los representantes (0, 1, 2, ...).
    representante_a_id = {}
    for q in range(n):
        r = encontrar(q)
        if r not in representante_a_id:
            representante_a_id[r] = len(representante_a_id)

    nuevo_delta = {}
    nuevos_finales = set()
    for q in range(n):
        nuevo_q = representante_a_id[encontrar(q)]
        if q in finales:
            nuevos_finales.add(nuevo_q)
        for a in simbolos:
            nuevo_destino = representante_a_id[encontrar(delta[(q, a)])]
            nuevo_delta[(nuevo_q, a)] = nuevo_destino

    nuevo_n = len(representante_a_id)
    return nuevo_n, simbolos, nuevos_finales, nuevo_delta


def dibujar_diagrama(ax, n, simbolos, finales, delta, titulo):
    """Dibuja el automata minimizado sobre un eje (Axes) de matplotlib,
    usando solo circulos y flechas -- no requiere ningun programa externo
    ni genera ningun archivo en disco.
    """
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11)

    radio_layout = 3.0
    radio_estado = 0.4

    if n == 1:
        posiciones = {0: (0, 0)}
    else:
        posiciones = {
            i: (radio_layout * math.cos(2 * math.pi * i / n + math.pi / 2),
                radio_layout * math.sin(2 * math.pi * i / n + math.pi / 2))
            for i in range(n)
        }

    # Flecha de "inicio" apuntando al estado 0
    x0, y0 = posiciones[0]
    ax.annotate("", xy=(x0 - radio_estado, y0), xytext=(x0 - radio_estado - 0.8, y0),
                arrowprops=dict(arrowstyle="-|>", lw=1.5, color="black"))

    # Estados (doble circulo para los estados finales)
    for q, (x, y) in posiciones.items():
        ax.add_patch(Circle((x, y), radio_estado, fill=False, lw=1.5, color="black"))
        if q in finales:
            ax.add_patch(Circle((x, y), radio_estado - 0.08, fill=False, lw=1.5, color="black"))
        ax.text(x, y, str(q), ha="center", va="center", fontsize=12)

    # Agrupar simbolos que comparten el mismo origen/destino en una sola flecha
    agrupado = {}
    for q in range(n):
        for a in simbolos:
            destino = delta[(q, a)]
            agrupado.setdefault((q, destino), []).append(a)

    for (origen, destino), etiquetas in agrupado.items():
        etiqueta = ",".join(etiquetas)
        xo, yo = posiciones[origen]
        xd, yd = posiciones[destino]

        if origen == destino:
            # bucle (self-loop)
            flecha = FancyArrowPatch(
                (xo + 0.15, yo + radio_estado), (xo - 0.15, yo + radio_estado),
                connectionstyle="arc3,rad=2.2", arrowstyle="-|>",
                mutation_scale=13, lw=1.2, color="black")
            ax.add_patch(flecha)
            ax.text(xo, yo + radio_estado + 0.9, etiqueta, ha="center", fontsize=10)
        else:
            dx, dy = xd - xo, yd - yo
            dist = math.hypot(dx, dy)
            ux, uy = dx / dist, dy / dist
            inicio = (xo + ux * radio_estado, yo + uy * radio_estado)
            fin = (xd - ux * radio_estado, yd - uy * radio_estado)
            flecha = FancyArrowPatch(
                inicio, fin, connectionstyle="arc3,rad=0.15", arrowstyle="-|>",
                mutation_scale=13, lw=1.2, color="black")
            ax.add_patch(flecha)
            mx, my = (inicio[0] + fin[0]) / 2, (inicio[1] + fin[1]) / 2
            nx, ny = -uy, ux
            ax.text(mx + nx * 0.35, my + ny * 0.35, etiqueta, ha="center", fontsize=10)

    margen = radio_layout + 1.5
    ax.set_xlim(-margen, margen)
    ax.set_ylim(-margen, margen)


c = int(siguiente_linea())

salidas = []
minimizados = []
for i in range(c):
    n, simbolos, finales, delta = leer_caso()
    pares = minimizar(n, simbolos, finales, delta)
    linea = " ".join(f"({p}, {q})" for p, q in pares)
    salidas.append(linea)
    minimizados.append(colapsar(n, simbolos, finales, delta, pares))

print("\n".join(salidas))

# Diagrama automatico de cada automaton minimizado, en una sola ventana.
# No se guarda ningun archivo; solo se muestra en pantalla.
try:
    import math
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch

    columnas = min(3, c)
    filas = math.ceil(c / columnas)
    fig, ejes = plt.subplots(filas, columnas, figsize=(5 * columnas, 5 * filas))
    ejes = [ejes] if c == 1 else ejes.flatten()

    for i, (n_min, simbolos_min, finales_min, delta_min) in enumerate(minimizados):
        dibujar_diagrama(ejes[i], n_min, simbolos_min, finales_min, delta_min,
                          titulo=f"Caso {i + 1} (minimizado)")
    for j in range(len(minimizados), len(ejes)):
        ejes[j].axis("off")

    fig.tight_layout()
    plt.show()
except ImportError:
    print("[diagram] matplotlib no esta instalado, se omite el diagrama "
          "(pip install matplotlib)", file=sys.stderr)