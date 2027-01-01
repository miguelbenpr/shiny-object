"""Simula un orden de trabajo dado en dos escenarios. JSON por stdin. Solo biblioteca estándar."""
import json
import sys
import unicodedata


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def entero(valor, clave):
    exigir(type(valor) is int and valor >= 0, f"{clave} debe ser un entero no negativo")
    return valor


def nombre(valor):
    exigir(isinstance(valor, str) and valor.strip() == valor and valor, "Nombre vacío o con espacios exteriores")
    return valor


def par(valor, clave):
    if not isinstance(valor, list):
        valor = [valor, valor]
    exigir(len(valor) == 2, f"{clave} requiere un valor o un par")
    a, b = [entero(n, clave) for n in valor]
    exigir(a <= b, f"Rango invertido en {clave}")
    return a, b


def normalizar(plan):
    """Unificar variantes de un responsable sin alterar los datos originales."""
    personas = {}

    def etiqueta(valor):
        forma = " ".join(unicodedata.normalize("NFC", nombre(valor)).split())
        return personas.setdefault(forma.casefold(), forma)

    tareas = [dict(t, quien=etiqueta(t["quien"])) if t["quien"] is not None else dict(t)
              for t in plan["tareas"]]
    ventanas = {}
    for clave, intervalos in plan.get("ventanas", {}).items():
        quien = etiqueta(clave)
        exigir(quien not in ventanas, f"Dos calendarios para {quien}. Unificar antes de calcular")
        unidos = []
        for inicio, fin in intervalos:
            if unidos and unidos[-1][1] == inicio:
                unidos[-1][1] = fin
            else:
                unidos.append([inicio, fin])
        ventanas[quien] = unidos
    return dict(plan, tareas=tareas, ventanas=ventanas)


def validar(plan):
    exigir(isinstance(plan, dict) and not set(plan) - {"limite", "presupuesto", "ventanas", "tareas"},
           "Revisar campos del plan")
    for campo in ("limite", "presupuesto"):
        if campo in plan:
            entero(plan[campo], campo)
    tareas = plan.get("tareas")
    exigir(isinstance(tareas, list) and tareas, "Faltan tareas")
    vistas, personas = set(), set()
    for t in tareas:
        exigir(isinstance(t, dict) and not set(t) - {"id", "quien", "dura", "tras", "desde", "coste"},
               "Revisar campos de tarea")
        clave = nombre(t.get("id"))
        exigir(clave not in vistas, f"ID duplicado {clave}")
        exigir("quien" in t, f"Falta quien en {clave}")
        if t["quien"] is not None:
            personas.add(nombre(t["quien"]))
        par(t.get("dura"), clave + " dura")
        entero(t.get("desde", 0), clave + " desde")
        if t.get("coste") is not None:
            par(t["coste"], clave + " coste")
        anteriores = t.get("tras", [])
        exigir(isinstance(anteriores, list), f"tras debe ser una lista en {clave}")
        for previo in anteriores:
            exigir(nombre(previo) in vistas, f"{clave} requiere {previo} antes. Revisar orden, ausencias o ciclos")
        vistas.add(clave)
    ventanas = plan.get("ventanas", {})
    exigir(isinstance(ventanas, dict), "Revisar ventanas")
    def canon(valor):
        return " ".join(unicodedata.normalize("NFC", nombre(valor)).split()).casefold()
    exigir({canon(v) for v in ventanas} <= {canon(p) for p in personas}, "Responsable desconocido en ventanas")
    for persona, intervalos in ventanas.items():
        exigir(isinstance(intervalos, list), f"Revisar ventanas de {persona}")
        anterior = -1
        for intervalo in intervalos:
            exigir(isinstance(intervalo, list), "Cada ventana requiere [inicio, fin]")
            a, b = par(intervalo, persona)
            exigir(anterior <= a < b, f"Ordenar y revisar ventanas solapadas de {persona}")
            anterior = b


def simular(plan, indice):
    fin, ultimo, carga, periodos = {}, {}, {}, {}
    ventanas = plan.get("ventanas", {})
    for t in plan["tareas"]:
        clave, quien = t["id"], t["quien"]
        duracion = par(t["dura"], "dura")[indice]
        previas = list(t.get("tras", []))
        if quien in ultimo:
            previas.append(ultimo[quien])
        inicio = max([t.get("desde", 0)] + [fin[p] for p in previas])
        if quien in ventanas and duracion:
            inicio = next((max(a, inicio) for a, b in ventanas[quien]
                           if max(a, inicio) + duracion <= b), None)
            if inicio is None:
                return {"bloqueo": clave, "responsable": quien, "causa": "sin ventana suficiente",
                        "tramos_previos": periodos}
        if quien is not None:
            ultimo[quien] = clave
            carga[quien] = carga.get(quien, 0) + duracion
        fin[clave] = inicio + duracion
        periodos[clave] = [inicio, fin[clave]]
    final = max(fin.values())
    resultado = {"tramos": periodos, "carga": carga, "fin": final}
    if "limite" in plan:
        resultado["margen_tiempo"] = plan["limite"] - final
    return resultado


def calcular(plan):
    validar(plan)
    plan = normalizar(plan)
    desconocidos = [t["id"] for t in plan["tareas"] if t.get("coste") is None]
    costes = [par(t["coste"], "coste") for t in plan["tareas"] if t.get("coste") is not None]
    totales = [sum(c[i] for c in costes) for i in (0, 1)]
    resultado = {"corto": simular(plan, 0), "largo": simular(plan, 1),
                 "coste_conocido": totales, "sin_coste_confirmado": desconocidos}
    if "presupuesto" in plan:
        saldo = [plan["presupuesto"] - n for n in totales]
        if not desconocidos:
            resultado["saldo_corto_largo"] = saldo
        if saldo[0] < 0:
            resultado["deficit_minimo"] = -saldo[0]
            resultado["estado_presupuesto"] = "excedido incluso en el mínimo conocido"
        elif saldo[1] < 0:
            resultado["estado_presupuesto"] = "riesgo de exceso con los costes conocidos"
        elif desconocidos:
            resultado["estado_presupuesto"] = "pendiente de costes"
        else:
            resultado["estado_presupuesto"] = "dentro del presupuesto modelado"
    return resultado


def objeto(pares):
    exigir(len(dict(pares)) == len(pares), "Campos JSON repetidos")
    return dict(pares)


if __name__ == "__main__":
    try:
        print(json.dumps(calcular(json.load(sys.stdin, object_pairs_hook=objeto)), ensure_ascii=False))
    except ValueError as error:
        sys.exit(f"Datos no válidos. {error}")
