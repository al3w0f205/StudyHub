# StudyHub — Guía Paso a Paso para Puesta en Marcha

Estos son los **8 pasos** en orden para llevar StudyHub de desarrollo a producción en tu Coolify/Proxmox.

---

## Paso 1 — PostgreSQL (Base de Datos)

### Opción A: PostgreSQL en Coolify (Recomendada)

1. Abre **Coolify** → **Projects** → tu proyecto
2. Click **+ New** → **Database** → **PostgreSQL**
3. Configura:
   - **Database Name**: `studyhub`
   - **Username**: `studyhub_user`
   - **Password**: genera uno fuerte
4. Click **Deploy**
5. Una vez activo, Coolify te muestra la **connection string interna**, algo como:

```
postgresql://studyhub_user:TuPassword@postgres-xxxxx:5432/studyhub
```

6. Copia esa URL — la usarás en el paso 2.

### Opción B: Ya tienes PostgreSQL en un LXC

Si ya tienes un PostgreSQL corriendo en otro LXC de Proxmox:

```bash
# Conectarte al LXC de PostgreSQL y crear la DB:
sudo -u postgres psql

CREATE USER studyhub_user WITH PASSWORD 'TuPasswordSeguro';
CREATE DATABASE studyhub OWNER studyhub_user;
GRANT ALL PRIVILEGES ON DATABASE studyhub TO studyhub_user;
\q
```

Tu URL sería: `postgresql://studyhub_user:TuPasswordSeguro@IP-DEL-LXC:5432/studyhub`

---

## Paso 2 — Migraciones (Crear Tablas)

Desde tu máquina de desarrollo (donde tienes el código):

### 2.1 Actualizar `.env` con la URL real

```env
DATABASE_URL="postgresql://studyhub_user:TuPassword@IP-O-HOSTNAME:5432/studyhub"
```

> [!IMPORTANT]
> Si la DB está en Coolify y aún estás en desarrollo local, necesitas que el puerto 5432 sea accesible desde tu máquina. Coolify permite exponer puertos públicos en la config del servicio de PostgreSQL.

### 2.2 Ejecutar la migración

```powershell
# En tu terminal de PowerShell, dentro del proyecto:
npx prisma migrate dev --name init
```

Esto creará:
- La carpeta `prisma/migrations/` con el SQL de migración
- Todas las tablas en PostgreSQL (User, Account, Session, Career, Category, Question, etc.)

### 2.3 Verificar

```powershell
npx prisma studio
```

Se abrirá un panel web en `http://localhost:5555` donde puedes ver todas las tablas vacías.

> [!NOTE]
> Si `prisma migrate dev` falla por conectividad, asegúrate de que:
> - La IP/hostname es correcta
> - El puerto 5432 está abierto
> - Las credenciales son correctas
> - Si estás en Proxmox, el firewall del LXC permite conexiones

---

## Paso 3 — Crear el Primer Administrador

```powershell
node scripts/create-admin.js
```

El script te pedirá:
```
═══════════════════════════════════════
  StudyHub — Crear Administrador
═══════════════════════════════════════

Nombre: Tu Nombre
Email: admin@studyhub.com
Contraseña: TuPasswordAdmin123!

✅ Administrador creado: admin@studyhub.com
```

> [!TIP]
> Guarda estas credenciales — las usarás para acceder al panel admin en `/auth/login?mode=admin`

### Verificar que funciona

```powershell
npm run dev
```

1. Navega a `http://localhost:3000/auth/login?mode=admin`
2. Ingresa el email y contraseña que acabas de crear
3. Deberías ver el **Dashboard Admin** (con métricas en 0)

---

## Paso 4 — Google OAuth (Login de Estudiantes)

### 4.1 Crear proyecto en Google Cloud Console

1. Ve a [console.cloud.google.com](https://console.cloud.google.com)
2. Crea un **nuevo proyecto** → nombre: "StudyHub"
3. Ve a **APIs & Services** → **OAuth consent screen**
4. Selecciona **External** → Click **Create**
5. Llena los campos:
   - **App name**: StudyHub
   - **User support email**: tu email
   - **Developer contact email**: tu email
6. Click **Save and Continue** (los scopes por defecto son suficientes)
7. En **Test users** → agrega tu email para probar
8. Click **Save and Continue** → **Back to Dashboard**

### 4.2 Crear credenciales OAuth

1. Ve a **APIs & Services** → **Credentials**
2. Click **+ Create Credentials** → **OAuth client ID**
3. Application type: **Web application**
4. Name: "StudyHub Web"
5. **Authorized redirect URIs** — agrega TODAS estas:

```
http://localhost:3000/api/auth/callback/google
https://studyhub.tudominio.com/api/auth/callback/google
```

> [!WARNING]
> La URI de callback debe ser **exacta**. El path es `/api/auth/callback/google` (así lo genera Auth.js). Si la URL no coincide, el login fallará con un error de redirect.

6. Click **Create**
7. Copia el **Client ID** y **Client Secret**

### 4.3 Configurar en `.env`

```env
AUTH_GOOGLE_ID="tu-client-id-de-google.apps.googleusercontent.com"
AUTH_GOOGLE_SECRET="GOCSPX-tu-client-secret"
```

### 4.4 Probar

```powershell
npm run dev
```

1. Navega a `http://localhost:3000/auth/login`
2. Click **"Continuar con Google"**
3. Selecciona tu cuenta de Google
4. Deberías ser redirigido al **Dashboard de estudiante**

---

## Paso 5 — MinIO (Almacenamiento de Comprobantes)

> Esto ya lo cubrimos en la guía anterior. Resumen rápido:

1. **Coolify** → New → Service → **MinIO** → Deploy
2. **Consola MinIO** (`:9001`) → Crear bucket `studyhub-receipts`
3. **Access Keys** → Generar par de credenciales
4. Actualizar `.env`:

```env
S3_ENDPOINT="http://minio:9000"
S3_ACCESS_KEY="tu-access-key"
S3_SECRET_KEY="tu-secret-key"
S3_BUCKET="studyhub-receipts"
S3_REGION="us-east-1"
```

---

## Paso 6 — Importar Preguntas

### 6.1 Preparar tu archivo JSON

Reemplaza `data/questions.json` con tus preguntas reales. El formato es:

```json
{
  "preguntas": [
    {
      "cat": "nombre-de-categoria",
      "q": "Texto de la pregunta",
      "opts": ["Opción A", "Opción B", "Opción C", "Opción D"],
      "ans": 1,
      "just": "Explicación de la respuesta correcta",
      "hint": "Pista para el estudiante"
    }
  ]
}
```

| Campo | Requerido | Descripción |
|---|---|---|
| `cat` | ✅ | Nombre de la categoría (se crea automáticamente) |
| `q` | ✅ | Texto de la pregunta |
| `opts` | ✅ | Array con mín. 2 opciones |
| `ans` | ✅ | Índice de la respuesta correcta (0-based) |
| `just` | ❌ | Justificación/explicación |
| `hint` | ❌ | Pista |

### 6.2 Ejecutar el seed

```powershell
node scripts/seed.js
```

Salida esperada:
```
📖 Reading questions from data/questions.json
📊 Found 2000 questions
📁 Found 15 unique categories: [calculo, anatomia, ...]
🎓 Created default career: General
  ✅ Created category: Calculo
  ✅ Created category: Anatomia
  ...

═══════════════════════════════════════
✅ Migration complete!
   Inserted: 2000 questions
   Skipped:  0 (invalid format)
   Categories: 15
═══════════════════════════════════════
```

> [!TIP]
> El script crea una carrera "General" por defecto y asigna todas las categorías ahí. Después puedes reorganizar las carreras y categorías desde el panel admin en `/admin/careers`.

### 6.3 Organizar carreras en el Admin

1. Ve a `/admin/careers` → Crea tus carreras reales (ej: "Medicina", "Derecho")
2. Ve a `/admin/categories` → Reasigna las categorías importadas a sus carreras correctas

> [!NOTE]
> Si quieres que el seed cree carreras específicas automáticamente, puedes modificar el JSON para incluir un campo `career` por cada pregunta, o editar `scripts/seed.js`.

---

## Paso 7 — Iconos PWA

Necesitas dos iconos PNG para que la PWA funcione correctamente.

### 7.1 Crear los iconos

Puedes usar tu logo o generar uno rápidamente.

> [!TIP]
> Si no tienes diseñador, herramientas como [favicon.io](https://favicon.io) o [realfavicongenerator.net](https://realfavicongenerator.net) pueden generar todos los tamaños a partir de un texto o imagen.

Necesitas en la carpeta `public/icons/`:
- `icon-192.png` (192×192 px)
- `icon-512.png` (512×512 px)

```powershell
# Crear la carpeta si no existe
mkdir -p public/icons
# Coloca tus iconos ahí:
# public/icons/icon-192.png
# public/icons/icon-512.png
```

---

## Paso 8 — Despliegue en Coolify

### 8.1 Subir el código a un repositorio Git

```powershell
cd c:\Users\power\Documents\StudyHub\StudyHub
git add -A
git commit -m "feat: initial StudyHub build"
git remote add origin https://github.com/tu-usuario/studyhub.git
git push -u origin main
```

### 8.2 Crear la app en Coolify

1. **Coolify** → **Projects** → tu proyecto
2. Click **+ New** → **Application**
3. Selecciona tu **repositorio Git** (conecta GitHub si no lo has hecho)
4. **Build Pack**: selecciona **Nixpacks** (detecta Next.js automáticamente)
5. **Branch**: `main`

### 8.3 Configurar variables de entorno en Coolify

En la pestaña **Environment Variables** de la app, agrega **todas** las variables:

```env
DATABASE_URL=postgresql://studyhub_user:password@postgres-xxxxx:5432/studyhub
AUTH_SECRET=03c769a6bf3c873135cb647223fc8bb4da8269e4d8a429f27ca7c4d609f4067a
AUTH_TRUST_HOST=true
AUTH_GOOGLE_ID=tu-client-id.apps.googleusercontent.com
AUTH_GOOGLE_SECRET=GOCSPX-tu-secret
S3_ENDPOINT=http://minio:9000
S3_ACCESS_KEY=tu-access-key
S3_SECRET_KEY=tu-secret-key
S3_BUCKET=studyhub-receipts
S3_REGION=us-east-1
NEXT_PUBLIC_APP_URL=https://studyhub.tudominio.com
NEXT_PUBLIC_APP_NAME=StudyHub
```

> [!IMPORTANT]
> - Usa las URLs **internas de Docker** para `DATABASE_URL` y `S3_ENDPOINT` si los servicios están en el mismo Coolify
> - `AUTH_TRUST_HOST=true` es necesario cuando hay un reverse proxy (Traefik)
> - Genera un **nuevo `AUTH_SECRET`** para producción: `openssl rand -base64 32`

### 8.4 Configurar dominio

1. En Coolify → pestaña **Settings** de tu app
2. **Domain**: `studyhub.tudominio.com`
3. Coolify generará automáticamente el certificado SSL via Let's Encrypt

### 8.5 Configurar el Build Command

En la configuración de la app en Coolify:

- **Install Command**: `npm install`
- **Build Command**: `npx prisma generate && npm run build`
- **Start Command**: `npm run start`
- **Port**: `3000`

### 8.6 Desplegar

Click **Deploy** y espera a que termine. Los logs te mostrarán el progreso.

### 8.7 Ejecutar migraciones en producción

Después del primer despliegue, necesitas ejecutar las migraciones una vez. En Coolify:

1. Ve a tu app → pestaña **Terminal**
2. Ejecuta:

```bash
npx prisma migrate deploy
```

> [!CAUTION]
> Usa `migrate deploy` (NO `migrate dev`) en producción. `migrate dev` es solo para desarrollo.

---

## Checklist Final

Después de completar todos los pasos, verifica:

- [ ] `https://studyhub.tudominio.com` → Landing page visible
- [ ] Login con Google funciona → redirige a Dashboard
- [ ] Login admin funciona → redirige a Admin panel
- [ ] Admin puede crear carreras y categorías
- [ ] Las preguntas importadas aparecen en el admin
- [ ] Un usuario con suscripción activa puede hacer cuestionarios
- [ ] El upload de comprobante de pago funciona
- [ ] El admin puede aprobar un pago y se activa la suscripción
- [ ] La PWA se puede instalar en el móvil

---

## Diagrama del Flujo Completo

```mermaid
graph LR
    A["1. PostgreSQL"] --> B["2. Migraciones"]
    B --> C["3. Crear Admin"]
    C --> D["4. Google OAuth"]
    D --> E["5. MinIO"]
    E --> F["6. Importar Preguntas"]
    F --> G["7. Iconos PWA"]
    G --> H["8. Deploy Coolify"]

    style A fill:#2563eb,color:#fff
    style B fill:#2563eb,color:#fff
    style C fill:#6366f1,color:#fff
    style D fill:#6366f1,color:#fff
    style E fill:#c53030,color:#fff
    style F fill:#059669,color:#fff
    style G fill:#059669,color:#fff
    style H fill:#f59e0b,color:#000
```

---

## Orden Recomendado de Ejecución

| # | Paso | Dónde | Tiempo estimado |
|---|---|---|---|
| 1 | PostgreSQL | Coolify | 2 min |
| 2 | Migraciones | Terminal local | 1 min |
| 3 | Crear Admin | Terminal local | 1 min |
| 4 | Google OAuth | Google Cloud Console | 10 min |
| 5 | MinIO | Coolify | 5 min |
| 6 | Importar Preguntas | Terminal local | 2 min |
| 7 | Iconos PWA | Local | 5 min |
| 8 | Deploy | Coolify | 10 min |
| | **Total** | | **~36 min** |
