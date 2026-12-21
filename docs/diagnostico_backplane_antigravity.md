# Diagnóstico del launcher Antigravity en Backplane

Fecha: 2026-12-20, 20:50 local.

## Evidencia observada

- El log conserva errores `could not start sh` de aproximadamente 20:43 y 20:46, anteriores a los procesos actuales.
- `where.exe sh` y `Get-Command sh` resuelven a `C:\Program Files\Git\usr\bin\sh.exe`.
- PATH de usuario, sistema y proceso actual incluyen `C:\Program Files\Git\usr\bin`; `sh -c ...` funciona en esta sesión.
- `backplane.exe`, `backplane-gpui.exe` y `backplane-hub.exe` se iniciaron alrededor de 20:49, después de los errores guardados. El log registra arranque limpio.
- El provider predeterminado es `antigravity`. `Get-Command agy` no encuentra el ejecutable en este proceso y no se ve en las carpetas de instalación habituales.

## Conclusión acotada

Git sí es visible en el proceso actual y `sh` funciona desde este entorno. Los errores consultados pertenecen a turnos anteriores al reinicio observado: no demuestran que el launcher actual siga fallando. Falta un turno nuevo de Antigravity después del arranque de 20:49 para confirmar que Backplane usa la ruta Git. No se puede establecer una causa raíz única del fallo original. El texto automático también sugiere instalar `agy`; si `sh` ya se resuelve, la ausencia de ese CLI puede convertirse en el siguiente bloqueo.

## Comprobación siguiente

1. Lanzar un turno de prueba Antigravity ahora, con el hub reiniciado. Si funciona, el fallo era estado de entorno anterior al reinicio.
2. Si reaparece `could not start sh`, capturar el evento nuevo con su hora y comparar PID/arranque del hub en `hub.log`; revisar que no haya otra instancia/servicio usando un entorno viejo. No reinstalar Git.
3. Si `sh` funciona y luego falla `agy`, instalar el CLI desde la fuente oficial o configurar el provider en Settings → Agents → Antigravity, iniciar sesión y comprobar el ejecutable en PATH.
4. Si persiste, exportar diagnóstico de Backplane junto con versión 0.17.2, rutas `sh`, PATH de proceso y evento nuevo. No adjuntar tokens ni credenciales.

No se cambió PATH ni se reinició el hub desde comandos; el reinicio ya había ocurrido al consultar el estado.
