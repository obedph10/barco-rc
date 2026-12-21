# Decisiones vigentes — revisión A

Fecha de corte: 2026-12-20.

## Arquitectura aprobada

- Barco recreativo monocasco de 400 mm para agua dulce tranquila, uso personal, primera fabricación en resina SLA (fabricación externa en el mismo fab que las PCB) y adaptación posterior a CNC sin CAM en esta revisión.
- Fabricación PCB: 2 capas FR4 1,6 mm, 1 oz, HASL sin plomo, máscara verde, tarifa base del fab; reglas DRC del fab aplicadas en `boards/power_ctrl/power_ctrl.kicad_dru`.
- Autonomía objetivo provisional: 30 min, 20 % de reserva y corriente media total objetivo <= 4 A. Son objetivos de diseño, no prestaciones medidas.
- Batería: Gens ace Soaring `GEA332S30X6GT`, LiPo 2S1P, 7,4 V, 3300 mAh, 30C, XT60; envolvente de diseño 138 x 47 x 17 mm y masa de cálculo 182 g, incluyendo tolerancias indicadas.
- Propulsión: motor Hobbywing SeaKing 2040 SL V2 4000 KV `30419010`, ESC SeaKing 30A V4 `30302061`, una hélice/eje sellado y timón con servo Hitec HS-5086WP.
- No se usa emisora/receptor RC comercial. El mando será un gamepad USB genérico de PC, modelo todavía no definido y cuya compatibilidad HID/DirectInput debe comprobarse físicamente.
- Enlace propio de dos extremos: una base portátil USB-host y una placa embarcada, ambas con `ESP32-S3-WROOM-1-N8`; comunicación directa ESP-NOW unicast cifrada, telemetría y prioridad a mando.
- Alimentación embarcada de lógica/radio: `TSR 1-2433`, 3,3 V/1 A desde la batería 2S. No depende del BEC del ESC. El BEC de 6 V queda reservado para el servo y se presupuestan 2 A continuos; el bloqueo de 1,8 A obliga a ensayar margen, temperatura y rearme.
- Componentes montados en PCB: solo referencias comprables en DigiKey, con MPN, SKU, encapsulado, MOQ, stock/fecha y alternativa antes de declarar cerrada la BOM. No se autoriza ninguna compra.

## Seguridad funcional

- Arranque siempre desarmado; habilitación deliberada y rearme manual solo con mandos en neutro.
- Avance: eje vertical del stick izquierdo. Timón: eje horizontal del stick derecho.
- Tramas periódicas con contador y caducidad. Pérdida de USB, radio, datos frescos, reinicio o caída de tensión ordena PWM neutro calibrado al ESC y timón centrado mientras haya alimentación.
- La última orden nunca se retransmite indefinidamente. Toda prueba inicial se hace sin hélice.

## Estado realmente existente en este corte

- CAD paramétrico SolidCraft, STEP y mallas de resina del casco modular, tapa, bandeja, pasos de eje/timón, protección de hélice y envolventes internas.
- La envolvente de batería se trasladó para separar motor y batería; PCB/receptor se apilan dentro de una caja secundaria y el ESC se reserva bajo la tapa. La interferencia batería-cable es intencionada; otras holguras requieren revisión final tras el rediseño ESP32.
- Script reproducible de masas, hidrostática, energía, RF, propulsión preliminar, presión de tapa, precarga, pistas y cableado; salida JSON generada.
- El esquema embarcado ya está capturado: auditoría KiCad ERC 0 errores/0 advertencias y netlist esperada coincidente (16 redes, 70 pines). La PCB embarcada de 60 × 40 mm (`boards/power_ctrl/power_ctrl.kicad_pcb`) ya está recolocada, ruteada al 100 % con plano GND continuo en `B.Cu` (respetando keepout de antena) y reglas DRC del fab (`boards/power_ctrl/power_ctrl.kicad_dru`): **0 errores DRC, 0 redes abiertas y 0 fallos de paridad** (quedan solo 105 advertencias de ancho de serigrafía 0,12 mm de librerías estándar KiCad frente a 0,15 mm del fab). La placa de base todavía no está capturada; no fabricar todavía.
- Existe una implementación C portátil del protocolo y failsafe con prueba unitaria básica. Faltan adaptadores ESP-IDF, USB-host HID real, ESP-NOW, PWM y telemetría.

## Resultados calculados, no ensayados

- Masa de cálculo 1,321 kg; calado 43,34 mm; francobordo 21,66 mm; GM 28,21 mm; reserva volumétrica 67,3 %; brazo longitudinal estimado -3,0 mm.
- Ciclo provisional no medido: 3,143 A medios y 3,686 A RMS; autonomía calculada 50,4 min nueva y 40,3 min a SOH 80 %. Debe sustituirse por registros de banco y agua.
- Enlace a 100 m con hipótesis de 10 dBm PIRE, 0 dBi RX y 3 dB de pérdidas: margen 25,15 dB respecto a sensibilidad típica -98,2 dBm; 5,15 dB tras reservar 20 dB por desvanecimiento. No constituye garantía de alcance ni usa sensibilidad garantizada.

## Brechas antes de fabricar u operar

- Rediseñar y verificar las dos placas KiCad; cerrar BOM DigiKey, ERC, DRC, anchos IPC-2152 y revisión visual/3D.
- Seleccionar y probar el gamepad real y su descriptor HID; desarrollar firmware de ambos extremos y ensayos de fallos.
- Validar hélice, corriente, RPM, empuje, temperatura, refrigeración del ESC y curva tiempo-corriente del fusible.
- Ensayar estanqueidad IP6X e IPX7 por separado y dinámicamente eje/pasos; verificar junta, respiradero, corrosión, UV y traslado por altitud.
- Confirmar normativa y permisos locales del embalse; no se declara conformidad, homologación ni autorización.
