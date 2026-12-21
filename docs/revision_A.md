# Revisión A integrada — barco RC 400 mm

Fecha de cálculo y consulta: 2026-12-20. Esta revisión es un prototipo de ingeniería; separa cálculos reproducibles, datos de fabricante y resultados que todavía requieren ensayo.

## Configuración

Casco monocasco de 400 mm, motor Hobbywing SeaKing 2040 SL V2 4000 KV `30419010`, ESC SeaKing 30A V4 `30302061`, servo HS-5086WP y batería Gens ace `GEA332S30X6GT` 2S 3,3 Ah. El control ya no usa una radio RC comercial: una base propia recibe un gamepad USB HID y enlaza por ESP-NOW cifrado con un `ESP32-S3-WROOM-1-N8` embarcado. El modelo de gamepad sigue abierto y no se supone que XInput sea HID.

## Resultados mecánicos calculados

El script `analysis/calculos_rev_a.py` integra las secciones del casco y calibra el volumen cerrado con la medida CAD de 2,2148 L. Para 1,321 kg de masa de diseño obtiene 1,3236 L desplazados, 43,34 mm de calado, 21,66 mm de francobordo, 67,3 % de reserva volumétrica y GM inicial de 28,21 mm. El LCG queda 3,01 mm a popa del LCB: el trimado es pequeño en el modelo lineal, pero debe comprobarse con lastre porque la masa de resina, cables y sellador aún es estimada.

La bandeja acepta la batería con envolvente de 138 × 47 × 17 mm, frente a 134 × 43 × 13 mm nominales y ±2 mm provisionales. La masa usada es 182 g, diez gramos sobre los 172 g publicados, más cableado incluido en la partida común. No debe comprimirse el pouch: usar cincha ancha y espuma lateral de celda cerrada, dejando libres cables y zona de hinchamiento. La holgura longitudinal con el motor es estrecha y se rechaza el montaje si los cables obligan a flexionar la celda.

La tapa de 226 × 94 mm, 4 mm y módulo supuesto 2,5 GPa arroja 0,43 mm de flecha en una placa simple bajo 21 kPa. Es un peor caso de traslado entre cotas, no una presión normal de operación; el cálculo no sustituye ensayo. La tapa debe tener nervios, junta continua, tornillería distribuida y respiradero hidrofóbico validado. Sin respiradero, abrir solo tras igualar temperatura y presión.

## Propulsión y energía

La batería nominal almacena 24,42 Wh. Con 20 % de reserva, el límite medio para 30 min es 5,28 A nueva y 4,224 A a SOH 80 %; se adopta objetivo ≤4 A. El ciclo provisional —10 % espera a 0,13 A, 20 % lento a 1,85 A, 60 % crucero a 3,25 A y 10 % aceleración a 8,1 A— da 3,143 A medios y 3,686 A RMS. No son mediciones: implican 50,4 min nueva y 40,3 min a SOH 80 %, que solo son válidos si el ensayo reproduce el ciclo.

Para hélice inicial de 22 × 24 mm, 22 200 rpm cargadas (75 % de KV·V) y coeficiente de potencia 0,075…0,12, la ley `P=Cp·ρ·n³·D⁵` da 19,5…31,3 W al eje. Con eficiencia conjunta 55…75 %, el orden de corriente es 3,5…7,7 A; por ello la estimación de 3,1 A medios no queda verificada. Se empieza con hélice ≤22 mm, límite de mando y registro de V/I/RPM/temperatura. Rechazar si la corriente sostenida supera el presupuesto térmico, si el ESC no se refrigera a baja velocidad o si no quedan 20 % de carga después de 30 min.

El mazo de propulsión no atraviesa la PCB: XT60, fusible automotriz provisional de 15 A junto a batería, cable 14 AWG en batería/ESC y 16 AWG en fases. A 15 A y 0,24 m de bucle 14 AWG se estiman 29,8 mV y 0,45 W. El valor final del fusible exige medir arranque/bloqueo y comparar sus curvas con cable, conector, ESC y batería; 30C es capacidad de descarga declarada, no consumo ni corriente de cortocircuito.

## Alimentación y seguridad electrónica

El BEC del ESC se limita a 6 V/2 A continuos y alimenta solo servo. El HS-5086WP puede bloquearse a 1,8 A; quedan 0,2 A nominales y, por tanto, no se considera margen suficiente sin ensayo de baja batería, bloqueo, temperatura y rearme. La lógica/radio se alimenta independientemente desde 2S por `TSR 1-2433`, 3,3 V/1 A. Con 160 mA medios y 500 mA pico supuestos a 3,3 V, demanda 78 mA media y 303 mA pico de batería en los peores rendimientos usados.

La entrada auxiliar incorpora PTC de 100 mA, SS14 contra inversión y TVS SMAJ12A. Las señales ESC/servo llevan 100 Ω y ESD de baja capacitancia. La precarga del mazo de potencia sigue pendiente de solución mecánica: 10 Ω/1 mF darían 0,84 A inicial, τ=10 ms y 35 mJ. A 2S no se justifica un spark gap: es poco repetible, erosiona electrodos y no limita bien energía; se prefieren precarga, fusible, TVS/ESD y distancias limpias. Mantener ≥0,25 mm entre redes de baja tensión en PCB, ≥1 mm alrededor de batería sin máscara expuesta y separación física de fases del motor/antena.

## Pistas de cobre y retornos

Preliminar para cobre exterior efectivo 35 µm y ΔT objetivo 10 °C. Los anchos IPC-2221 aportados como contraste son 0,30/0,78/1,37/2,77 mm para 1/2/3/5 A; deben revalidarse con IPC-2152, cobre real, temperatura de la caja y cuellos de pads.

| Red y retorno | Longitud CAD objetivo | Nominal / peor / pico | Ancho calculado contraste | Adoptado | Caída y pérdida calculadas |
|---|---:|---:|---:|---:|---:|
| BEC6V J3→F2→J4; retorno GND J4→J3 | 42 mm por conductor | 0,35 / 1,8 / 1,8 A bloqueo | 0,70 mm a 1,8 A | 1,50 mm, sin vías | 24,8 mV y 44,7 mW por conductor a 1,8 A |
| +3V3 U1→U2; retorno plano GND | 55 mm máximo | 0,16 / 0,50 / 0,60 A RF | <0,30 mm | 0,78 mm; si cambia de capa, 2 vías 0,8/0,4 | 17,4 mV y 8,7 mW a 0,5 A |
| VBAT auxiliar J1→F1→D1→U1; retorno GND | 35 mm | 0,08 / 0,31 / 0,50 A | <0,30 mm | 0,30 mm mínimo | 2,3 mV y 0,09 mW a 40 mA; recalcular a pico |
| PWM ESC/servo y retornos | <60 mm | <10 mA | señal | 0,25 mm, 100 Ω serie | caída despreciable; ESD junto al conector |

La PCB debe usar plano GND continuo, no compartir el tramo de retorno del servo con el módulo RF y mantener el área de antena sin cobre, componentes ni metal del futuro CNC.

## Radio

A 2,4 GHz y 100 m, FSPL=80,05 dB. Con PIRE de diseño de 10 dBm, ganancia RX 0 dBi y 3 dB de pérdidas, `Prx=-73,05 dBm`. Frente a sensibilidad típica —no garantizada— de −98,2 dBm a 1 Mbps y PER 8 %, el margen es 25,15 dB; reservando 20 dB para agua, orientación e interferencia quedan 5,15 dB. La primera zona de Fresnel tiene radio 1,77 m en el punto medio, imposible de despejar por completo sobre el agua. Los 100 m son solo alcance de cálculo: validar RSSI/PER/latencia, ida y telemetría de retorno, con parada por pérdida y recuperación manual.

## Estanqueidad y materiales

Objetivo IP67 solo para los compartimentos de electrónica y batería. IP6X e IPX7 se ensayan por separado; además se requieren salpicadura dinámica, ciclos térmicos y eje girando. Casco de resina de ingeniería tenaz con postcurado completo y recubrimiento epoxi/PU resistente UV; no asumir que una resina fotopolímera desnuda tolera inmersión. Junta de silicona VMQ 40–50 Shore A, sección provisional 2,5 mm, compresión objetivo 20–25 % (ranura final tras medir junta real). Tornillos A4, insertos compatibles y barrera dieléctrica entre metales distintos. Eje de acero inoxidable marino, grasa compatible y doble labio; penetraciones mediante prensaestopas IP68 comerciales seleccionados por diámetro real.

## Estado de archivos

El CAD SolidCraft, STEP y mallas están generados y sin fallos de features registrados; las mallas conservan avisos de ángulo agudo en proa y popa. El esquema embarcado tiene auditoría ERC 0 errores/0 advertencias y su netlist esperada coincide. La placa embarcada (`boards/power_ctrl/power_ctrl.kicad_pcb`) está recolocada y ruteada al 100 % con plano GND en `B.Cu` (zona de antena libre de cobre) y reglas DRC del fab (`power_ctrl.kicad_dru`), cerrando con **0 errores DRC, 0 redes abiertas y 0 fallos de paridad** (solo advertencias de trazo de serigrafía 0,12 mm de librerías estándar KiCad). El render 3D confirma orientación general, conectores accesibles y antena en el borde. La placa de base no está capturada. El código portátil demuestra transiciones básicas de failsafe, pero no sustituye firmware ESP-IDF ni prueba con gamepad.
