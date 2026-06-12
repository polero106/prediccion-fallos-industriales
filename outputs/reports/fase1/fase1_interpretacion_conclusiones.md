# Fase 1. Interpretacion y conclusiones

## 1. Objetivo de la interpretacion

El analisis exploratorio permite entender como se comportan los sensores de la maquina y que variables parecen estar mas relacionadas con la aparicion de fallos. A partir de las tablas y graficos generados en `fase1_analisis_exploratorio.md`, esta seccion interpreta los resultados desde una perspectiva industrial y de negocio.

El objetivo no es solo describir los datos, sino identificar senales utiles para un sistema de mantenimiento predictivo.

## 2. Interpretacion de la distribucion de sensores

Imagen analizada: `outputs/figures/fase1/fase1_distribuciones_sensores.png`

![Distribuciones de sensores](../../figures/fase1/fase1_distribuciones_sensores.png)

Las distribuciones muestran que varias variables tienen rangos limitados y valores discretos. Esto ocurre en sensores como `AQ`, `USS`, `CS`, `VOC`, `IP` y `tempMode`. Es probable que estas variables representen niveles, modos de funcionamiento o mediciones discretizadas.

La variable `footfall` presenta una distribucion muy desigual. La mayoria de registros se concentran en valores bajos, pero existen valores extremos muy altos. Industrialmente, esto podria representar momentos puntuales de alta actividad alrededor de la maquina, interferencias externas o situaciones poco habituales en el entorno de produccion. Esta variable debe revisarse en la fase de calidad de datos porque puede afectar al entrenamiento de modelos si no se trata correctamente.

`Temperature` y `RP` tienen un comportamiento mas amplio. La temperatura es especialmente importante desde mantenimiento, ya que incrementos anormales pueden estar asociados a friccion, sobrecarga, mala refrigeracion o desgaste de componentes. `RP`, al representar posicion rotacional o RPM, puede ayudar a interpretar el regimen de funcionamiento de la maquina.

## 3. Interpretacion de la variable objetivo `fail`

Imagen analizada: `outputs/figures/fase1/fase1_distribucion_fail.png`

![Distribucion de fail](../../figures/fase1/fase1_distribucion_fail.png)

La variable objetivo presenta 551 registros sin fallo y 393 registros con fallo. Esto supone aproximadamente un 58.37% de funcionamiento correcto y un 41.63% de fallos.

Desde el punto de vista del aprendizaje automatico, no se observa un desbalanceo extremo entre clases. La clase de fallo tiene suficiente representacion para que un modelo pueda aprender patrones asociados a averias.

Sin embargo, desde una perspectiva industrial, no todos los errores tienen el mismo coste. Un falso negativo, es decir, predecir que la maquina funcionara correctamente cuando realmente fallara, puede provocar paradas no planificadas, reparaciones urgentes, perdida de produccion y aumento de costes. Por ello, en fases posteriores no deberia evaluarse el modelo solo con accuracy. Sera importante usar metricas como recall de la clase `fail = 1`, precision, F1-score, matriz de confusion y ROC-AUC.

## 4. Interpretacion de correlaciones entre sensores

Imagen analizada: `outputs/figures/fase1/fase1_matriz_correlacion.png`

![Matriz de correlacion](../../figures/fase1/fase1_matriz_correlacion.png)

La matriz de correlacion muestra relaciones relevantes entre sensores. La correlacion positiva entre `AQ` y `VOC` indica que la calidad del aire y los compuestos organicos volatiles evolucionan de forma relacionada. En un entorno industrial, esto puede significar que cuando la maquina opera en condiciones anormales se generan emisiones, particulas, gases o deterioro ambiental medible.

Tambien aparece una relacion negativa entre `USS` y `VOC`. Esto sugiere que cuando aumentan los compuestos volatiles, las lecturas del sensor ultrasonico tienden a disminuir. Desde una lectura tecnica, podria estar relacionado con cambios fisicos en la maquina, vibraciones, distancia, presencia de elementos cercanos o alteraciones en el entorno de medicion.

La relacion entre `IP` y `Temperature` tambien es relevante. Si la presion de entrada y la temperatura aumentan conjuntamente, podria existir una condicion operativa de mayor exigencia para la maquina. Aunque `IP` por si sola no sea la variable mas relacionada con el fallo, puede aportar informacion cuando se combine con otras variables.

## 5. Interpretacion de sensores segun fallo

Imagenes analizadas:

- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`

![Sensores por fail](../../figures/fase1/fase1_sensores_por_fail.png)

La comparacion principal se realiza sin `footfall`, ya que esta variable tiene valores extremos muy superiores al resto y dificultaba la lectura de los sensores con menor rango. Al separar `footfall`, la comparacion de `VOC`, `AQ`, `USS`, `Temperature` e `IP` se aprecia con mas claridad.

La comparacion de sensores entre `fail = 0` y `fail = 1` muestra diferencias claras. La variable `VOC` aumenta de forma muy marcada cuando hay fallo. Esto la convierte en una de las variables candidatas mas importantes para detectar riesgo.

`AQ` tambien presenta valores mas altos en registros con fallo. Esta relacion refuerza la idea de que el deterioro ambiental o la calidad del aire estan vinculados al comportamiento anomalo de la maquina.

`USS` muestra el patron contrario: sus valores son menores cuando existe fallo. Este comportamiento es interesante porque aporta una senal diferente a `VOC` y `AQ`. Mientras algunos sensores aumentan ante el riesgo, el sensor ultrasonico disminuye. Esta combinacion puede ser util para construir reglas de alerta o modelos predictivos mas robustos.

`Temperature` tambien tiende a ser mas alta cuando hay fallo, aunque la diferencia es menos intensa que en `VOC` o `AQ`. Industrialmente, esto puede asociarse a sobrecalentamiento, friccion, sobrecarga o degradacion progresiva.

![Footfall por fail](../../figures/fase1/fase1_footfall_por_fail_log.png)

`footfall` se representa en una imagen separada usando la transformacion `log(1 + footfall)` para poder observar mejor su distribucion sin que los valores extremos dominen toda la escala. Esta variable presenta valores muy altos en algunos registros, por lo que mezclarla con sensores de escala reducida ocultaba los patrones del resto. En terminos industriales, `footfall` podria representar actividad externa alrededor de la maquina, pero su variabilidad elevada obliga a revisarla con cuidado en la fase de calidad de datos.

![Sensores por fail en subgraficos](../../figures/fase1/fase1_sensores_por_fail_subplots.png)

La version por subgraficos permite observar cada sensor con su propia escala. Esta representacion es la mas adecuada para comparar patrones cuando las variables no comparten rango. Refuerza la lectura de que `VOC`, `AQ`, `USS` y `Temperature` son las variables mas interesantes para explicar diferencias entre funcionamiento correcto y fallo.

## 6. Hipotesis sobre variables que podrian influir en fallos

A partir del analisis, se plantean las siguientes hipotesis:

1. `VOC` podria ser un indicador temprano de fallo, ya que sus valores son mucho mas altos cuando `fail = 1`.
2. `AQ` podria reflejar deterioro del entorno operativo o emisiones asociadas a funcionamiento anomalo.
3. `USS` podria captar alteraciones fisicas o mecanicas de la maquina, ya que disminuye cuando aparecen fallos.
4. `Temperature` podria actuar como senal secundaria de sobrecarga, friccion o mala refrigeracion.
5. La combinacion de `VOC` alto, `AQ` alto, `USS` bajo y `Temperature` elevada podria definir un perfil claro de riesgo.
6. Variables como `IP`, `RP`, `tempMode` y `CS` podrian no explicar el fallo de forma aislada, pero si aportar valor en modelos que capturen interacciones.
7. `footfall` deberia revisarse por sus valores extremos, aunque inicialmente no parece ser el principal factor asociado al fallo.

## 7. Conclusion industrial y de negocio

Los datos muestran senales claras que pueden ser utiles para anticipar fallos en la maquina. Las variables mas relevantes en esta fase son `VOC`, `AQ`, `USS` y `Temperature`.

Desde el punto de vista industrial, los fallos parecen estar asociados a un deterioro de las condiciones de operacion: aumento de compuestos volatiles, peor calidad del aire, cambios en la lectura ultrasonica y mayor temperatura. Esto sugiere que el fallo no aparece de forma aislada, sino acompanado de patrones medibles en los sensores.

Desde el punto de vista de negocio, un sistema predictivo basado en estas variables podria ayudar a reducir paradas no planificadas, priorizar inspecciones, anticipar mantenimiento y disminuir costes correctivos. En las siguientes fases sera importante limpiar posibles valores extremos, crear variables derivadas y entrenar modelos que prioricen la deteccion de fallos reales.
