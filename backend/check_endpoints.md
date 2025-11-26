# Verificación de Endpoints

Para verificar que el controlador se está cargando correctamente:

1. **Recompilar el proyecto:**
   ```bash
   cd backend
   mvn clean compile
   ```

2. **Si hay errores, corregirlos primero**

3. **Iniciar el servidor:**
   ```bash
   mvn spring-boot:run
   ```

4. **Verificar en los logs que aparezca:**
   ```
   Mapped "{[/api/facial-emotions]}" onto ...
   Mapped "{[/api/facial-emotions/detect]}" onto ...
   ```

5. **Probar el endpoint directamente:**
   - Abrir navegador: `http://localhost:8080/api/facial-emotions`
   - O usar curl: `curl http://localhost:8080/api/facial-emotions`

Si el endpoint no aparece en los logs, el controlador no se está cargando.

