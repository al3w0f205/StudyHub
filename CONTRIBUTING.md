# Guía de Contribución para StudyHub

¡Gracias por tu interés en contribuir a StudyHub! Para asegurar la calidad y mantenibilidad del código, seguimos estrictamente principios de **Clean Code** y estándares empresariales.

## 1. Estrategia de Ramas (GitFlow)

- `main`: Rama de producción. Contiene código estable. **No se permiten commits directos**.
- `develop`: Rama de desarrollo principal. **No se permiten commits directos**.
- `feature/*`, `bugfix/*`, `hotfix/*`: Ramas temporales de trabajo.

**Flujo de trabajo:**
1. Crea una nueva rama a partir de `develop`: `git checkout -b feature/mi-nueva-funcionalidad develop`
2. Trabaja en tu funcionalidad.
3. Haz commits siguiendo la convención (ver abajo).
4. Crea un Pull Request hacia la rama `develop`.
5. Una vez aprobado y que el CI pase, se integrará a `develop`.

## 2. Convención de Commits

Utilizamos [Conventional Commits](https://www.conventionalcommits.org/). Tu mensaje de commit debe tener el siguiente formato:

```
<tipo>(<alcance opcional>): <descripción>

[cuerpo opcional]

[pie opcional]
```

**Tipos comunes:**
- `feat`: Una nueva característica.
- `fix`: Solución de un error.
- `refactor`: Cambio de código que no soluciona un error ni añade funcionalidad, pero mejora la estructura (ej. Clean Code).
- `docs`: Cambios en la documentación.
- `test`: Añadir o corregir pruebas.
- `chore`: Tareas de mantenimiento, actualización de dependencias, etc.

Ejemplo: `feat(auth): agregar inicio de sesión con Google`

## 3. Clean Code y Estándares de Programación

Siguiendo las enseñanzas del Tío Bob (Robert C. Martin):
- **Nombres con significado:** Usa nombres que revelen la intención de las variables y funciones. Evita nombres de una sola letra.
- **Funciones pequeñas:** Las funciones deben hacer una sola cosa y ser cortas.
- **No comentes código malo, reescríbelo:** Si tu código necesita un comentario para explicar *qué* hace, probablemente debas refactorizarlo para que sea auto-explicativo.
- **Formateo y Linting:** Antes de cada commit, ejecuta `npm run lint`. El código mal formateado será rechazado por el CI.
- **Pruebas:** Asegúrate de agregar o modificar las pruebas (Jest / Playwright) correspondientes a tus cambios.

## 4. Configuración del Entorno Local

1. Clona el repositorio e instala las dependencias:
   ```bash
   npm install
   ```
2. Levanta la base de datos de desarrollo y ejecuta las migraciones:
   ```bash
   npm run db:push
   ```
3. Inicia el servidor de desarrollo:
   ```bash
   npm run dev
   ```
4. Para ejecutar las pruebas y validar el linting localmente:
   ```bash
   npm run test
   npm run lint
   ```
