# Firmware de referencia — revisión A

`common/protocol.*` fija el formato de mando y una máquina de estados comprobable sin hardware. No es aún firmware flasheable: faltan los adaptadores ESP-IDF para USB-host HID, ESP-NOW cifrado, PWM y telemetría.

La base debe muestrear el gamepad, validar que el descriptor corresponde a un HID compatible, aplicar zona muerta/calibración y emitir cada 20 ms. Al desconectarse USB o vencer su vigilancia, genera tramas explícitas de paro; nunca recicla el último valor. El barco acepta solo tramas con CRC, secuencia nueva y edad local menor de 120 ms. Arranca desarmado y exige neutro estable durante 1 s más un evento manual de armado.

Prueba de la lógica portátil:

```powershell
gcc -std=c11 -Wall -Wextra -Werror firmware/common/protocol.c firmware/tests/test_failsafe.c -o firmware/tests/test_failsafe.exe
firmware/tests/test_failsafe.exe
```

Antes de mover una hélice deben probarse además reinicio de cada extremo, caída de 5 V, batería baja, mando desconectado, trama corrupta/repetida, bloqueo del servo y pérdida/interferencia RF.
