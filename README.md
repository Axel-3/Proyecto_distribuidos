# FutStore
**Plataforma Distribuida de E-commerce para Venta de Playeras de Fútbol**

> Proyecto final de Sistemas Distribuidos, semestre 2026-2  
> Profesora: Yasmine Macedo Reza  
> Facultad de Ingeniería, UNAM

---

## Equipo de Desarrollo

| # | Integrante | Módulo |
|---|---|---|
| 1 | Bohorquez Oclica Nancy | Gestión de Usuarios |
| 2 | Limon Sosa Zair Odin | Catálogo de Playeras |
| 3 | Gutierrez Murillo Axel | Carrito de Compras |
| 4 | Torres Delgadillo Samuel Mixcoatl | Procesamiento de Pedidos |
| 5 | Pacheco Chavarria Arturo Iván | Administración de Inventario |
| 6 | Villagrán Segura Denisse Abril | Estadísticas y Reportes |

---

## Arquitectura del Sistema

El sistema opera con **4 contenedores Docker** comunicados en una red interna:

```
┌─────────────────────────────────────────────────────────────┐
│                         CLIENTE                             │
│                    http://localhost                         │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP :80
                      ▼
┌─────────────────────────────────────────────────────────────┐
│          Contenedor 1: Nginx (Proxy Inverso)                │
│     Sirve el frontend estático y enruta las peticiones      │
│                                                             │
│   /api/*   ──────────────────────────────────►  :5000      │
│   /stats/* ──────────────────────────────────►  :5001      │
└────────────────┬────────────────────────────────────────────┘
                 │                         │
        /api/*   │                /stats/* │
                 ▼                         ▼
┌───────────────────────┐    ┌───────────────────────────────┐
│  Contenedor 2         │    │  Contenedor 4                 │
│  Flask Core API       │    │  Flask Stats                  │
│  Lógica de negocio    │    │  Microservicio de estadísticas│
│  Auth, Catálogo,      │    │  Top ventas, Ingresos         │
│  Carrito, Pedidos,    │    │                               │
│  Admin                │    │                               │
└──────────┬────────────┘    └───────────┬───────────────────┘
           │                             │
           └──────────┬──────────────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │   Contenedor 3          │
        │   PostgreSQL            │
        │   Base de datos         │
        │   (users, products,     │
        │    orders, cart...)     │
        └─────────────────────────┘
```

---

## Requisitos Previos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/), que incluye Docker y Docker Compose
- Git (solo para clonar el repositorio)
- Navegador web moderno (Chrome, Firefox, Edge)

---

## Instalación y Arranque

```bash
# 1. Clonar el repositorio
git clone https://github.com/Axel-3/Proyecto_distribuidos.git
cd Proyecto_distribuidos

# 2. Levantar todos los contenedores
docker compose up --build
```

La primera vez descarga las imágenes base (~400 MB) y puede tardar 3-5 minutos.  
El sistema está listo cuando aparecen los logs de los 4 servicios.

**Abrir en el navegador:** http://localhost

Para detener: `Ctrl + C`, luego `docker compose down`

---

## Credenciales de Prueba

| Rol | Email | Contraseña |
|---|---|---|
| Administrador | admin@futstore.com | admin123 |
| Cliente (crear uno nuevo) | — | — |

---

## Guía de Usuario: Casos de Uso

### Módulo 1 · Gestión de Usuarios *(Nancy)*

#### CU-01 · Registrar nuevo usuario

1. Ir a **http://localhost/register.html**
2. Llenar el formulario:
   - **Nombre completo:** tu nombre
   - **Correo electrónico:** un email válido
   - **Contraseña:** mínimo 6 caracteres
   - **Confirmar contraseña:** repetir la misma
3. Clic en **"Registrarse"**
4. El sistema redirige automáticamente al catálogo con la sesión iniciada

> Endpoint llamado: `POST /api/auth/register`

---

#### CU-02 · Iniciar sesión

1. Ir a **http://localhost/login.html**
2. Ingresar email y contraseña registrados
3. Clic en **"Entrar"**
4. El sistema redirige al catálogo; la navbar muestra tu nombre y opciones de usuario

> Endpoint llamado: `POST /api/auth/login`

---

### Módulo 2 · Catálogo *(Zair)*

#### CU-03 · Consultar catálogo global

1. Ir a **http://localhost** (o hacer clic en "Catálogo" en la navbar)
2. Se muestran todas las playeras disponibles en tarjetas con foto, equipo, liga y precio
3. No requiere iniciar sesión

> Endpoint llamado: `GET /api/catalog`

---

#### CU-04 · Filtrar búsqueda de playeras

1. En el catálogo, usar los filtros en la parte superior:
   - **Equipo:** escribir el nombre, por ejemplo `Barcelona` o `América`
   - **Liga:** seleccionar del menú (LaLiga, Premier League, Liga MX…)
   - **Talla:** seleccionar S, M, L o XL
2. Clic en **"Buscar"**
3. La cuadrícula se actualiza mostrando solo las playeras que coinciden
4. Clic en **"✕"** para limpiar los filtros y ver todo de nuevo

> Endpoint llamado: `GET /api/catalog/filter?team=&liga=&talla=`

---

### Módulo 3 · Carrito de Compras *(Axel)*

> **Nota:** Requiere haber iniciado sesión.

#### CU-05 · Agregar producto al carrito

1. En el catálogo, hacer clic en **"Agregar"** sobre cualquier playera
2. Si no hay sesión activa, el sistema redirige automáticamente al login
3. En el modal que aparece:
   - Seleccionar la **talla** deseada (se muestra el stock disponible)
   - Ajustar la **cantidad** si es necesario
4. Clic en **"Agregar"**
5. Aparece una notificación de confirmación en la esquina inferior

> Endpoint llamado: `POST /api/cart`

---

#### CU-06 · Eliminar producto del carrito

1. Ir a **http://localhost/cart.html** (o clic en "Carrito" en la navbar)
2. La tabla muestra todos los productos agregados con subtotales
3. Clic en el **ícono de basura** en la fila del producto a eliminar
4. El producto desaparece y el total se actualiza automáticamente

> Endpoint llamado: `DELETE /api/cart/<id>`

---

### Módulo 4 · Procesamiento de Pedidos *(Samuel)*

> **Nota:** Requiere haber iniciado sesión y tener al menos un producto en el carrito.

#### CU-07 · Realizar Checkout

1. Ir a **http://localhost/cart.html**
2. Verificar que el carrito tenga los productos deseados
3. Clic en **"Proceder al Checkout"**
4. En el modal de confirmación, revisar el total y clic en **"Confirmar Compra"**
5. El sistema procesa el pedido, descuenta el stock y vacía el carrito
6. Redirige automáticamente al historial de compras

> Endpoint llamado: `POST /api/orders/checkout`

---

#### CU-08 · Consultar historial de compras

1. Ir a **http://localhost/history.html** (o clic en "Mis Pedidos" en la navbar)
2. Se muestra la lista de todos los pedidos realizados, del más reciente al más antiguo
3. Hacer clic en cualquier pedido para expandirlo y ver el detalle de los artículos

> Endpoint llamado: `GET /api/orders/history`

---

### Módulo 5 · Administración de Inventario *(Arturo)*

> **Nota:** Requiere iniciar sesión como **administrador** (`admin@futstore.com` / `admin123`).

#### CU-09 · Registrar nueva playera

1. Iniciar sesión con la cuenta admin
2. Ir a **http://localhost/admin.html** (o clic en "Admin" en la navbar)
3. Asegurarse de estar en la pestaña **"Registrar Playera"**
4. Llenar el formulario:
   - **Nombre:** nombre descriptivo de la playera (ej. `Playera Tercera 2024/25`)
   - **Precio:** precio en pesos mexicanos
   - **Equipo:** nombre del club (ej. `FC Barcelona`)
   - **Liga:** seleccionar del menú desplegable
   - **URL de imagen:** pegar una URL de imagen (opcional)
   - **Tallas y Stock:** indicar cuántas unidades hay de cada talla (S, M, L, XL)
5. Clic en **"Registrar Playera"**
6. Mensaje de confirmación con el ID asignado; la playera ya aparece en el catálogo

> Endpoint llamado: `POST /api/admin/products`

---

#### CU-10 · Actualizar inventario / precio

1. En el panel admin, clic en la pestaña **"Actualizar Inventario / Precio"**
2. La tabla muestra todas las playeras con su stock total actual
3. Hacer clic en **"Editar"** en la fila del producto a modificar
4. En el modal:
   - Cambiar el **precio** si es necesario
   - Actualizar el **stock** de cada talla (solo los valores que quieras cambiar)
5. Clic en **"Guardar Cambios"**
6. Los cambios se aplican inmediatamente; se refleja en el catálogo y en el stock

> Endpoint llamado: `PUT /api/admin/products/<id>`

---

### Módulo 6 · Estadísticas y Reportes *(Denisse)*

> Este módulo es atendido por el **microservicio Flask Stats** (contenedor separado en puerto 5001).  
> **Nota:** Requiere haber iniciado sesión.

#### CU-11 · Consultar Top Ventas

1. Ir a **http://localhost/stats.html** (clic en "Stats" en la navbar)
2. La sección **"Top Playeras más Vendidas"** carga automáticamente
3. Se muestra un ranking con barra de progreso y medallas para los tres primeros
4. Usar el menú **"Mostrar"** para cambiar entre top 5, 10 o 15
5. Cada fila muestra: posición, playera, equipo, liga, precio, unidades vendidas e ingresos generados

> Endpoint llamado: `GET /stats/top-ventas?limit=10`

---

#### CU-12 · Generar reporte de ingresos

1. En **http://localhost/stats.html**, ir a la sección **"Reporte de Ingresos"**
2. Opción A, ver todo el período: clic en **"Todo el período"** (sin fechas)
3. Opción B, filtrar por fechas:
   - Seleccionar fecha de inicio en **"Desde"**
   - Seleccionar fecha de fin en **"Hasta"**
   - Clic en **"Consultar"**
4. Se muestran 4 tarjetas de resumen:
   - **Pedidos totales:** número de órdenes procesadas
   - **Ingresos totales:** suma de todos los pedidos en el período
   - **Ticket promedio:** valor promedio por pedido
   - **Clientes únicos:** usuarios distintos que compraron
5. Debajo, una tabla con el desglose mes a mes

> Endpoint llamado: `GET /stats/ingresos?from=2024-01-01&to=2024-12-31`

---

## Flujo Completo de Prueba (Demo)

Secuencia recomendada para demostrar todos los casos de uso de principio a fin:

```
1. Abrir http://localhost                      → ver catálogo (CU-03)
2. Filtrar por "Liga MX"                       → ver solo playeras mexicanas (CU-04)
3. Ir a /register.html → crear cuenta nueva   → (CU-01)
4. Agregar 2-3 playeras al carrito            → (CU-05)
5. Ir a /cart.html → eliminar una playera     → (CU-06)
6. Clic "Checkout" → confirmar pedido         → (CU-07)
7. Ir a /history.html → ver el pedido         → (CU-08)
8. Cerrar sesión → login como admin           → (CU-02)
9. Ir a /admin.html → registrar playera nueva → (CU-09)
10. Editar precio/stock de una playera        → (CU-10)
11. Ir a /stats.html → ver top ventas         → (CU-11)
12. Consultar reporte de ingresos del mes     → (CU-12)
```

---

## Referencia de Endpoints

### Flask Core API, puerto 5000

| Método | Endpoint | Descripción | Auth |
|---|---|---|---|
| POST | `/api/auth/register` | Registrar usuario | No |
| POST | `/api/auth/login` | Iniciar sesión | No |
| GET | `/api/catalog` | Obtener todas las playeras | No |
| GET | `/api/catalog/filter` | Filtrar por equipo/liga/talla | No |
| GET | `/api/catalog/<id>` | Detalle de producto con tallas | No |
| GET | `/api/cart` | Ver carrito del usuario | Sí |
| POST | `/api/cart` | Agregar producto al carrito | Sí |
| DELETE | `/api/cart/<id>` | Eliminar ítem del carrito | Sí |
| POST | `/api/orders/checkout` | Procesar pedido | Sí |
| GET | `/api/orders/history` | Historial de pedidos | Sí |
| GET | `/api/admin/products` | Listar productos (admin) | Admin |
| POST | `/api/admin/products` | Crear producto (admin) | Admin |
| PUT | `/api/admin/products/<id>` | Actualizar producto (admin) | Admin |

### Flask Stats Microservice, puerto 5001

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/stats/top-ventas?limit=N` | Top N playeras más vendidas |
| GET | `/stats/ingresos?from=&to=` | Reporte de ingresos por período |
| GET | `/stats/health` | Estado del microservicio |

---

## Comandos Útiles

```bash
# Levantar el sistema completo
docker compose up --build

# Levantar en segundo plano
docker compose up -d --build

# Ver logs de un servicio específico
docker compose logs flask-core
docker compose logs flask-stats
docker compose logs nginx
docker compose logs db

# Detener y limpiar (mantiene los datos)
docker compose down

# Detener y borrar todos los datos (reinicio completo)
docker compose down -v

# Reconstruir solo un servicio tras cambios en Python
docker compose up --build flask-core
docker compose up --build flask-stats
```

---

## Estructura del Proyecto

```
Proyecto_distribuidos/
├── docker-compose.yml          # Orquestación de contenedores
├── db/
│   └── init.sql                # Schema y datos de prueba
├── flask-core/                 # Contenedor 2: API principal
│   ├── app.py                  # Punto de entrada y registro de blueprints
│   ├── utils.py                # Conexión BD y autenticación JWT
│   └── routes/
│       ├── auth.py             # Módulo 1: Usuarios (Nancy)
│       ├── catalog.py          # Módulo 2: Catálogo (Zair)
│       ├── cart.py             # Módulo 3: Carrito (Axel)
│       ├── orders.py           # Módulo 4: Pedidos (Samuel)
│       └── admin.py            # Módulo 5: Admin (Arturo)
├── flask-stats/                # Contenedor 4: microservicio de estadísticas
│   └── app.py                  # Módulo 6: Estadísticas (Denisse)
└── nginx/                      # Contenedor 1: proxy inverso y frontend
    ├── nginx.conf
    └── html/
        ├── index.html          # Catálogo principal
        ├── login.html          # Inicio de sesión
        ├── register.html       # Registro
        ├── cart.html           # Carrito de compras
        ├── history.html        # Historial de pedidos
        ├── admin.html          # Panel de administración
        ├── stats.html          # Dashboard de estadísticas
        └── js/app.js           # Utilidades JavaScript compartidas
```
