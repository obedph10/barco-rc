# Fabricación, montaje y pruebas graduales

## Antes de imprimir

1. Confirmar volumen de impresión, resina, contracción y orientación. Los módulos llevan drenajes; ampliar o reposicionar si el proceso deja bolsas cerradas. No imprimir una cavidad sellada con resina líquida atrapada.
2. Imprimir cupones de junta, insertos y penetraciones. Medir contracción XYZ, diámetro real y par de extracción antes de modificar el casco.
3. Mantener alineación paramétrica y espigas; usar epoxi estructural compatible. La división de resina no define aún la estrategia CNC: para mecanizado directo revisar accesos, radios de herramienta y espesores; para molde agregar desmoldeo y partición. No generar CAM.

## Montaje seco

1. Desbarbar sin adelgazar superficies de sellado. Postcurar y recubrir conforme a la ficha de la resina.
2. Colocar eje, timón, guarda y servo sin batería. Verificar giro libre y que la guarda impide contacto casual con hélice sin interferir con el flujo.
3. Insertar un patrón de 138 × 47 × 17 mm; debe entrar y salir sin palanca, sin tocar motor ni doblar cables. Sujetar por cincha, nunca comprimir el pouch.
4. Presentar cajas, PCB y ESC. Mantener ventana RF no metálica, antena por encima del agua y libre de cobre/metal/cables. Los tubos del ESC requieren pasamuros y abrazaderas; comprobar flujo a baja velocidad.
5. Comprimir junta 20–25 % solo tras medir la sección real. Apriete cruzado y limitado; registrar par. Rechazar roscas pasadas, junta pellizcada o plano alabeado.

## Estanqueidad sin electrónica

1. Ensayar por separado eje estático, timón, mangueras y prensaestopas, con papel indicador seco dentro.
2. Salpicadura progresiva y 30 min en agua poco profunda con lastre inerte. Inspeccionar cada 5 min inicialmente.
3. Inmersión IPX7 solo sobre cajas conforme al método aplicable de IEC 60529; IP6X se evalúa por separado. El casco requiere además eje girando, ciclos térmicos y presión por manipulación.
4. Rechazar ante cualquier gota en cajas, cambio de masa no explicado, burbujas persistentes, grieta, junta desplazada o corrosión.

## Flotación y trimado

Usar 1,321 kg de lastre distribuido a los LCG/KG del presupuesto. Objetivos: calado 43,3 mm, francobordo ≥21 mm y escora pequeña. Rechazar si francobordo <18 mm, embarca agua al girarlo, el LCG exige >10 mm de traslado de batería o la masa excede el margen. Actualizar el script con masas medidas.

## Banco eléctrico, siempre sin hélice

1. Comprobar polaridad, fusible, aislamiento y continuidad. Energizar lógica con fuente limitada; registrar pico y rizado de 3,3 V.
2. Calibrar PWM neutro del ESC con motor desacoplado. Confirmar que arranque, reset, brownout y pérdida de señal producen neutro.
3. Bloquear el servo solo con pulsos breves instrumentados; medir 6 V, corriente, temperatura y rearme. No aceptar brownout del ESP32 ni orden sostenida.
4. Con motor sin hélice, medir I0, RPM, temperatura y ruido conducido. Parar ante vibración, rozamiento, >80 °C sin caracterizar o 3,3 V fuera de tolerancia.

## Comunicación y fallos

Verificar descriptor del gamepad y mapa de ejes. Ejecutar desconexión USB, cable intermitente, descriptor inesperado, tramas corruptas/repetidas, pérdida de 20/100/120/500 ms, reinicio de base/barco, batería baja y E-stop. Cada caso debe llevar ESC a neutro y timón al centro; el rearme exige neutro estable y acción manual.

En tierra medir RSSI/PER/latencia a distancias crecientes; repetir sobre agua con observador, recuperación y límites de 10, 25, 50 y solo entonces 100 m. El criterio de operación se fija con margen medido, no con FSPL. Probar coexistencia con Wi-Fi/Bluetooth y motor a varios regímenes.

## Propulsión en agua

Primero con hélice ≤22 mm y límite de gas. Registrar tensión por celda, corriente media/RMS/pico, RPM, temperaturas, velocidad y energía durante 5, 15 y 30 min. Rechazar si se exceden 4 A medios en el perfil, 20 % de reserva, temperaturas de ficha, cavitación persistente, entrada de agua o failsafe inseguro. Solo aumentar hélice o límite después de cerrar la curva corriente–temperatura.
