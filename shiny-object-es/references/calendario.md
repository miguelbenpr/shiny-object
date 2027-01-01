# Comprobar si cabe el plan

Usar si hay plazos, cargas o costes que dificulten calcular a simple vista. Preparar los datos a partir del proyecto. No pedir JSON al usuario. Si falta Python o el caso requiere otra representación, comprobar por tabla o cálculo equivalente. Para sumas simples calcular directamente.

## Preparación

- Elegir una unidad entera común (por ejemplo, bloques de 30 minutos) y un origen 0. Convertir jornadas, esperas, husos y días no laborables a la misma escala. Usar ventanas si hay interrupciones. No sumar días naturales a horas de trabajo como si fueran intercambiables.
- Incluir trabajo pendiente, corrección, validación y entrega. Indicar de dónde proceden los rangos. Separar esfuerzo humano de esperas externas. No asignar una duración inventada a tareas sin estimación. Calcular en su lugar el tiempo máximo que queda y hacer explícito lo que falta.
- Enumerar tareas por orden de dependencia y, para cada responsable, por orden de ejecución decidido. Usar un solo identificador por persona, también si se la nombra por su función. El comprobador unifica mayúsculas y minúsculas. Distinguir homónimos mediante identificadores diferentes. Cada tarea ocupa un bloque continuo. Partir explícitamente el trabajo divisible y encadenar sus fragmentos. Si se necesitan varias personas simultáneamente, comprobar las agendas por separado.
- Ejecutar desde la raíz de la skill con Python 3 y el JSON por entrada estándar.

```sh
python3 scripts/comprobar_plan.py <<'JSON'
{
  "limite": 8, "presupuesto": 12000,
  "ventanas": {"Ana": [[0, 4], [5, 9]]},
  "tareas": [
    {"id":"muestra", "quien":"Ana", "dura":[2,3], "coste":[8000,10000]},
    {"id":"respuesta", "quien":null, "dura":2, "tras":["muestra"], "coste":0},
    {"id":"ficha", "quien":"Ana", "dura":1, "tras":["muestra"], "coste":0},
    {"id":"revision", "quien":"Ana", "dura":[1,2], "tras":["respuesta","ficha"], "coste":2500}
  ]
}
JSON
```

- Exigir en cada tarea id único, quien (null solo para esperas o hitos sin recurso), dura (entero o par de mínimo y máximo). Admitir tras (lista de requisitos previos), desde (instante mínimo de inicio) y coste en unidades monetarias menores de la misma moneda (p. ej., céntimos), entero o par. Usar 0 solo si se sabe que no hay desembolso. Omitir el coste desconocido.
- Admitir limite, presupuesto y ventanas como opcionales. Unir automáticamente ventanas adyacentes de un responsable. Revisar cualquier solapamiento. Contar desde el inicio incluido hasta el fin excluido. Sin ventanas para un recurso, el cálculo supone disponibilidad continua y puede subestimar la duración. Indicar el supuesto si importa.

## Interpretación

Para el ejemplo en horas y céntimos de euro, terminar en la hora 6 u 7 con 1–2 h de margen. El coste va de 105 a 125 €. Con 120 € disponibles faltan 5 € en el extremo caro. El plazo por sí solo no justifica comprometer el gasto.

- Leer corto y largo como extremos de los datos introducidos, sin asignarles probabilidades. Si solo cabe el corto, proponer un ajuste concreto y recalcular. Ante bloqueo, revisar primero el orden de tareas independientes y las ventanas. El script simula un orden, sin optimizarlo ni demostrar imposibilidad universal.
- Examinar el tramo que determina la entrega, las cargas por persona y cualquier plazo intermedio. Comprobar aparte liquidez por fecha, pausas, riesgos fuera del rango y requisitos no modelados. Si faltan costes, comunicar el subtotal conocido y la indeterminación del saldo. Si ese subtotal mínimo ya excede el presupuesto, destacar el déficit mínimo sin esperar a obtener el resto de precios. Contrastar el resultado decisivo por otra vía. Mostrar al usuario la consecuencia y la alternativa, omitir la salida técnica salvo petición.
