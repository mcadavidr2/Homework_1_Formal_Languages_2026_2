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


c = int(siguiente_linea())

salidas = []
for i in range(c):
    n, simbolos, finales, delta = leer_caso()
    pares = minimizar(n, simbolos, finales, delta)
    linea = " ".join(f"({p}, {q})" for p, q in pares)
    salidas.append(linea)

print("\n".join(salidas))