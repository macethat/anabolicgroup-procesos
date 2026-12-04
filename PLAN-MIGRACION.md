# Plan de migración: sitio nuevo al dominio principal

**Objetivo:** reemplazar WordPress en `anabolicgroup.com` por el catálogo Flask, sin perder información y con vuelta atrás posible.

**Estado actual**
- WordPress + WooCommerce en `anabolicgroup.com` → `/home/abgroup/web/anabolicgroup.com/public_html`
- Base de WordPress: `wp_buDIJ_*` (misma base del hosting)
- Catálogo nuevo: `/home/abgroup/catalogo` (Flask + Gunicorn en `127.0.0.1:8000`, `catalogo.service`)
- Publicado hoy como proxy PHP en `test.anabolicgroup.com`
- Base del catálogo: `abgroup_catalogo` (independiente de WordPress)
- DNS del dominio ya apunta al servidor y el SSL es válido → **no hay propagación que esperar**

---

## Fase 0 — Decisiones previas (antes de ejecutar)

1. **Ventana:** 30–45 minutos. El corte real (rename de carpetas) son ~2 minutos; el resto es verificación.
2. **Qué se conserva de WordPress:** solo como respaldo (no se sirve). Se guarda 30 días.
3. **Redirecciones:** sí. Sin ellas se pierden las visitas y el posicionamiento de las fichas viejas.
4. **Dominio canónico:** `https://anabolicgroup.com` con `www` redirigido al ápice (o al revés, pero uno solo).

---

## Fase 1 — Respaldos (sin downtime, ~10 min)

| Paso | Acción | Verificación |
|---|---|---|
| 1.1 | `tar` de los archivos de WordPress (public_html) a `/home/abgroup/backups/wp-files-20261204.tar.gz` | tamaño > 0 y `tar -tzf` lista archivos |
| 1.2 | `mysqldump` de la base de WordPress (todas las tablas `wp_buDIJ_`) a `/home/abgroup/backups/wp-db-20261204.sql.gz` | el dump termina con `Dump completed` |
| 1.3 | `mysqldump` de `abgroup_catalogo` (por si acaso) | idem |
| 1.4 | Copia de `wp-config.php`, `.htaccess` y certificados de la cuenta | existen y abren |
| 1.5 | Descargar los tres respaldos a local (`C:\anabolicgroup\backups\`) | pesos coinciden |

> Regla: no se borra nada hasta que los respaldos estén **descargados y verificados**, no solo creados.

---

## Fase 2 — Preparar el sitio nuevo para el dominio principal (sin downtime, ~20 min)

1. **Proxy PHP:** cambiar el host de respaldo `test.anabolicgroup.com` → `anabolicgroup.com` en `index.php`.
2. **robots.txt:** hoy responde `Disallow: /` (bloquea indexación). Al publicar debe permitir y apuntar al sitemap:
   ```
   User-agent: *
   Allow: /
   Sitemap: https://anabolicgroup.com/sitemap.xml
   ```
3. **Sitemap:** generar `/sitemap.xml` con las 61 fichas publicadas (ruta nueva en Flask).
4. **Redirecciones 301** (proxy PHP o `.htaccess`):
   | Viejo (WooCommerce) | Nuevo |
   |---|---|
   | `/product/<slug-viejo>/` | `/producto/<slug-nuevo>/` |
   | `/product-category/<slug>/` | `/categoria/<slug>/` |
   | `/product-brand/<slug>/` | `/marca/<slug>/` |
   | `/shop/`, `/tienda/` | `/#catalogo` |
   | `/cart/`, `/checkout/`, `/my-account/` | `/#catalogo` |
   El mapa producto→producto sale de `wc_links.csv` (96 filas) cruzado con los slugs nuevos.
5. **Verificación en el subdominio test** (antes del corte): cada URL nueva responde 200, las imágenes cargan, canonical apunta al dominio final.
6. **SEO:** confirmar `canonical`, `og:url` y JSON-LD con `https://anabolicgroup.com` (se resuelven solos con `X-Forwarded-Host`).

---

## Fase 3 — Corte (ventana de ~5 min)

1. Activar modo mantenimiento breve (opcional) o aceptar 2 minutos de 503.
2. Renombrar el docroot de WordPress:
   `mv public_html public_html_wp_20261204`
3. Crear `public_html` nuevo y copiar desde el subdominio test: `index.php`, `.htaccess`, `static/`.
4. Confirmar que la app sigue arriba: `curl -s 127.0.0.1:8000/health`.
5. Primeras pruebas:
   - `https://anabolicgroup.com/` → 200 y título correcto
   - `/producto/<slug>/` → 200
   - una imagen `/static/img/<archivo>-v2.webp` → 200
   - `?p=2` → paginación
   - `/buscar?q=trembolona` → 2 resultados
6. Probar una redirección: `/product/<slug-viejo>/` → 301 al slug nuevo.

> El servicio de Flask **no se toca**: sigue escuchando en `127.0.0.1:8000`. Solo cambia quién le pasa las peticiones.

---

## Fase 4 — Verificación (30–60 min)

- [ ] Home, 3 fichas (una por marca), categoría, marca, búsqueda y paginación
- [ ] WhatsApp abre con el mensaje correcto
- [ ] Móvil (390), tablet (768) y desktop
- [ ] `canonical`, `og:url` y JSON-LD con el dominio correcto
- [ ] `robots.txt` permite y lista el sitemap
- [ ] 301 de productos, categorías y marcas
- [ ] SSL válido en ápice y `www`
- [ ] Logs sin errores 500 (`journalctl --user -u catalogo.service`, logs de Apache)

---

## Fase 5 — Limpieza (48 h a 30 días)

1. **48 h:** si todo está estable, dar de baja `test.anabolicgroup.com` (primero comprobar que no queden enlaces internos apuntando ahí).
2. **7 días:** borrar `public_html_wp_20261204` del servidor (los respaldos siguen descargados).
3. **30 días:** borrar la base de WordPress del hosting; conservar el `.sql.gz` local.
4. Revisar Search Console: enviar sitemap nuevo y verificar que las 301 se registran.

---

## Rollback (si algo falla)

1. `mv public_html public_html_catalogo_fallido`
2. `mv public_html_wp_20261204 public_html`
3. Restaurar la base de WordPress solo si hubo escrituras (no debería: el sitio nuevo usa otra base).
4. Tiempo estimado de vuelta atrás: **5 minutos**.

> Condición para limpiar WordPress: 7 días sin incidencias y con los respaldos descargados.

---

## Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| Perder posicionamiento por no redirigir | Mapa 301 completo generado antes del corte |
| Google indexa el subdominio test | `robots.txt` con `Disallow` en test hasta el corte; `noindex` si se mantiene |
| Enlaces antiguos en redes/WhatsApp | 301 activas desde el minuto 1 |
| Caída del servicio Flask | `systemctl status` + reinicio; el proxy devuelve 502 claro |
| Pérdida de datos | triple respaldo (servidor, local, base) verificado |

---

## Orden recomendado (resumen)

1. Respaldos y descarga.
2. Preparar proxy, robots, sitemap y 301 **en el subdominio test**.
3. Probar todo en test.
4. Corte: renombrar docroot, publicar proxy, verificar.
5. Limpiar test y WordPress según plazos.

**Tiempo total estimado:** 1 h de trabajo + 30 días de retención.
