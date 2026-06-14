# Fase 1. Interpretación y conclusiones

## 1. Objetivo de la interpretación

El análisis exploratorio permite entender como se comportan los sensores de la máquina y que variables parecen estar más relacionadas con la aparicion de fallos. A partir de las tablas y gráficos generados en `fase1_análisis_exploratorio.md`, esta seccion interpreta los resultados desde una perspectiva industrial y de negocio.

El objetivo no es solo describir los datos, sino identificar señales útiles para un sistema de mantenimiento predictivo.

## 2. Interpretación de la distribución de sensores

Imagen analizada: `outputs/figures/fase1/fase1_distribuciónes_sensores.png`

![Distribuciónes de sensores](../../figures/fase1/fase1_distribuciónes_sensores.png)

Las distribuciónes muestran que varias variables tienen rangos limitados y valores discretos. Esto ocurre en sensores como `AQ`, `USS`, `CS`, `VOC`, `IP` y `tempMode`. Es probable que estas variables representen niveles, modos de funcionamiento o mediciones discretizadas.

La variable `footfall` presenta una distribución muy desigual. La mayoria de registros se concentran en valores bajos, pero existen valores extremos muy altos. Industrialmente, esto podría representar momentos puntuales de alta actividad alrededor de la máquina, interferencias externas o situaciones poco habituales en el entorno de produccion. Esta variable debe revisarse en la fase de calidad de datos porque puede afectar al entrenamiento de modelos si no se trata correctamente.

`Temperature` y `RP` tienen un comportamiento más amplio. La temperatura es especialmente importante desde mantenimiento, ya que incrementos anormales pueden estar asociados a friccion, sobrecarga, mala refrigeracion o desgaste de componentes. `RP`, al representar posicion rotacional o RPM, puede ayudar a interpretar el regimen de funcionamiento de la máquina.

## 3. Interpretación de la variable objetivo `fail`

Imagen analizada: `outputs/figures/fase1/fase1_distribución_fail.png`

![Distribución de fail](../../figures/fase1/fase1_distribución_fail.png)

La variable objetivo presenta 551 registros sin fallo y 393 registros con fallo. Esto supone aproximadamente un 58.37% de funcionamiento correcto y un 41.63% de fallos.

Desde el punto de vista del aprendizaje automatico, no se observa un desbalanceo extremo entre clases. La clase de fallo tiene suficiente representacion para que un modelo pueda aprender patrones asociados a averías.

Sin embargo, desde una perspectiva industrial, no todos los errores tienen el mismo coste. Un falso negativo, es decir, predecir que la máquina funcionara correctamente cuando realmente fallara, puede provocar paradas no planificadas, reparaciones urgentes, perdida de produccion y aumento de costes. Por ello, en fases posteriores no debería evaluarse el modelo solo con accuracy. Sera importante usar métricas como recall de la clase `fail = 1`, precision, F1-score, matriz de confusion y ROC-AUC.

## 4. Interpretación de correlaciónes entre sensores

Imagen analizada: `outputs/figures/fase1/fase1_matriz_correlación.png`

![Matriz de correlación](../../figures/fase1/fase1_matriz_correlación.png)

La matriz de correlación muestra relaciónes relevantes entre sensores. La correlación positiva entre `AQ` y `VOC` indica que la calidad del aire y los compuestos orgánicos volátiles evolucionan de forma relaciónada. En un entorno industrial, esto puede significar que cuando la máquina opera en condiciónes anormales se generan emisiones, particulas, gases o deterioro ambiental medible.

También aparece una relación negativa entre `USS` y `VOC`. Esto sugiere que cuando aumentan los compuestos volátiles, las lecturas del sensor ultrasonico tienden a disminuir. Desde una lectura técnica, podría estar relaciónado con cambios fisicos en la máquina, vibraciones, distancia, presencia de elementos cercanos o alteraciones en el entorno de medicion.

La relación entre `IP` y `Temperature` también es relevante. Si la presion de entrada y la temperatura aumentan conjuntamente, podría existir una condición operativa de mayor exigencia para la máquina. Aunque `IP` por si sola no sea la variable más relaciónada con el fallo, puede aportar información cuando se combine con otras variables.

## 5. Interpretación de sensores según fallo

Imagenes analizadas:

- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`

![Sensores por fail](../../figures/fase1/fase1_sensores_por_fail.png)

La comparación principal se realiza sin `footfall`, ya que esta variable tiene valores extremos muy superiores al resto y dificultaba la lectura de los sensores con menor rango. Al separar `footfall`, la comparación de `VOC`, `AQ`, `USS`, `Temperature` e `IP` se aprecia con más claridad.

La comparación de sensores entre `fail = 0` y `fail = 1` muestra diferencias claras. La variable `VOC` aumenta de forma muy marcada cuando hay fallo. Esto la convierte en una de las variables candidatas más importantes para detectar riesgo.

`AQ` también presenta valores más altos en registros con fallo. Esta relación refuerza la idea de que el deterioro ambiental o la calidad del aire estan vinculados al comportamiento anomalo de la máquina.

`USS` muestra el patron contrario: sus valores son menores cuando existe fallo. Este comportamiento es interesante porque aporta una señal diferente a `VOC` y `AQ`. Mientras algunos sensores aumentan ante el riesgo, el sensor ultrasonico disminuye. Esta combinacion puede ser útil para construir reglas de alerta o modelos predictivos más robustos.

`Temperature` también tiende a ser más alta cuando hay fallo, aunque la diferencia es menos intensa que en `VOC` o `AQ`. Industrialmente, esto puede asociarse a sobrecalentamiento, friccion, sobrecarga o degradacion progresiva.

![Footfall por fail](../../figures/fase1/fase1_footfall_por_fail_log.png)

`footfall` se representa en una imagen separada usando la transformacion `log(1 + footfall)` para poder observar mejor su distribución sin que los valores extremos dominen toda la escala. Esta variable presenta valores muy altos en algunos registros, por lo que mezclarla con sensores de escala reducida ocultaba los patrones del resto. En terminos industriales, `footfall` podría representar actividad externa alrededor de la máquina, pero su variabilidad elevada obliga a revisarla con cuidado en la fase de calidad de datos.

![Sensores por fail en subgráficos](../../figures/fase1/fase1_sensores_por_fail_subplots.png)

La version por subgráficos permite observar cada sensor con su propia escala. Esta representacion es la más adecuada para comparar patrones cuando las variables no comparten rango. Refuerza la lectura de que `VOC`, `AQ`, `USS` y `Temperature` son las variables más interesantes para explicar diferencias entre funcionamiento correcto y fallo.

## 6. Hipótesis sobre variables que podrían influir en fallos

A partir del análisis, se plantean las siguientes hipótesis:

1. `VOC` podría ser un indicador temprano de fallo, ya que sus valores son mucho más altos cuando `fail = 1`.
2. `AQ` podría reflejar deterioro del entorno operativo o emisiones asociadas a funcionamiento anomalo.
3. `USS` podría captar alteraciones físicas o mecánicas de la máquina, ya que disminuye cuando aparecen fallos.
4. `Temperature` podría actuar como señal secundaria de sobrecarga, friccion o mala refrigeracion.
5. La combinacion de `VOC` alto, `AQ` alto, `USS` bajo y `Temperature` elevada podría definir un perfil claro de riesgo.
6. Variables como `IP`, `RP`, `tempMode` y `CS` podrían no explicar el fallo de forma aislada, pero si aportar valor en modelos que capturen interacciónes.
7. `footfall` debería revisarse por sus valores extremos, aunque inicialmente no parece ser el principal factor asociado al fallo.

## 7. Conclusion industrial y de negocio

Los datos muestran señales claras que pueden ser útiles para anticipar fallos en la máquina. Las variables más relevantes en esta fase son `VOC`, `AQ`, `USS` y `Temperature`.

Desde el punto de vista industrial, los fallos parecen estar asociados a un deterioro de las condiciónes de operación: aumento de compuestos volátiles, peor calidad del aire, cambios en la lectura ultrasonica y mayor temperatura. Esto sugiere que el fallo no aparece de forma aislada, sino acompanado de patrones medibles en los sensores.

Desde el punto de vista de negocio, un sistema predictivo basado en estas variables podría ayudar a reducir paradas no planificadas, priorizar inspecciones, anticipar mantenimiento y disminuir costes correctivos. En las siguientes fases sera importante limpiar posibles valores extremos, crear variables derivadas y entrenar modelos que prioricen la detección de fallos reales.


