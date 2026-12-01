# Referencias de webs de brokers de seguros (Europa)

Objetivo: extraer patrones para diseñar una web óptima de correduría de seguros.
Fecha: 2026-11-24. Medición real con navegador (Performance API + Tranco).

## Metodología

| Parámetro | Señal medida | Fuente |
|---|---|---|
| Tráfico | rank Tranco (popularidad de dominio) | tranco-list.eu (proxy, no visitas) |
| Velocidad | TTFB, DOMContentLoaded, Load, LCP, nº requests, peso transferido | Performance API en la propia página |
| Contenido | nº enlaces, h2, palabras, hub de insights, idiomas | DOM |
| Diseño/UX | responsive (overflow móvil), jerarquía, navegación, CTA, elementos rotos | emulación 390x844 + captura |

Pesos usados (para "referencia de diseño"): Diseño 35%, Contenido 25%, Velocidad 25%, Tráfico 15%.

## Resultados

| Sitio | País | Tranco | TTFB | LCP | Peso | Req | Enlaces | Idiomas | Nota |
|---|---|---|---|---|---|---|---|---|---|
| Howden | UK | 63.509 | 1,3 s | 8,4 s | 4,6 MB | 96 | 343 | 65 | **8,0** |
| Lockton | global | 10.527 | 1,5 s | 6,9 s | 0,5 MB | 75 | 70 | 1 | 7,2 |
| GrECo | AT | 696.941 | 2,0 s | 4,5 s | 1,5 MB | 95 | 247 | 19 | 6,9 |
| Clear Insurance | UK | >1M | 1,5 s | – | 0,3 MB | 5 | 10 | 1 | 6,7 |
| Schouten Zekerheid | NL | 1,27M | 1,3 s | – | 2,2 MB | 77 | 130 | 2 | 6,4 |
| IberAssekuranz | ES | >1M | **15,8 s** | – | – | 84 | 49 | 1 | **2,0** |

## Qué copiar de cada una

### 1. Howden (howdengroup.com) — referencia principal
- Navegación por **sector y por servicio** (By Sector / Insurance / Employee Benefits / Retirement / Risk Advisory / Specialty).
- Tipografía enorme como identidad; el logo ocupa el hero. Mucha personalidad, poco ruido.
- Hub de **News & Insights** potente: es la base de su SEO.
- Detecta país del visitante (nos mostró aviso de Panamá) sin bloquear el contenido.
- Contra: 4,6 MB y LCP 8,4 s. Bonita pero pesada.

### 2. GrECo (greco.services) — referencia de especialización
- Navegación por **industria** (14: aviación, energía, construcción, marina, agro...). Es el mejor ejemplo de "hablar el idioma del cliente".
- **19 idiomas** con selector de países.
- Contenido propio con marca ("HORIZON – Risk Thoughts") y sección de sostenibilidad.
- Contra: DCL 22 s. Mucho JS.

### 3. Schouten Zekerheid (schoutenzekerheid.nl) — referencia de arquitectura por necesidad
- Menú por **tipo de riesgo**, no por producto: responsabilidad, logística, continuidad, empleados, seguridad digital, movilidad, financiero.
- Estructura ideal para un broker pyme: el cliente llega con un problema, no con un producto.

### 4. Clear Insurance (clearinsurance.co.uk) — referencia de conversión
- Web ligera (267 KB, 5 requests) y CTA de **cotización** claro.
- Enfoque producto (hogar, propiedad especializada).
- Contra: contenido escaso, sin blog.

## Antimodelo: IberAssekuranz
- **TTFB 15,8 s**. La home nunca termina de cargar; el slider se duplica tres veces.
- Menú por estructura interna (HOME / EMPRESA / EQUIPO) en vez de por necesidad del cliente.
- 223 palabras en portada, sin propuesta de valor.
- Aviso de incidente de seguridad en portada.
- Es el ejemplo perfecto de lo que NO hacer.

## Patrones para la web óptima

1. **Hero con propuesta de valor + CTA único** (cotizar / hablar con un especialista). Howden falla aquí: es bonito pero no convierte.
2. **Navegación por necesidad o sector**, nunca por organigrama.
3. **Hub de contenidos** (insights por sector) como motor SEO; 1 artículo/semana mínimo.
4. **Multiidioma real** si hay clientes internacionales (GrECo: 19).
5. **Presupuesto de rendimiento**: LCP < 2,5 s, < 1 MB, < 50 requests. Ninguna de las 6 lo cumple.
6. **Confianza**: registro DGSFP, aseguradoras representadas, equipo con nombre y foto, casos.
7. **Contacto omnipresente**: teléfono, email, WhatsApp, formulario corto.
8. **Geo sin secuestro**: adaptar contenido, no redirigir (Lockton nos mandó a Caribe/Centroamérica por IP).

## Siguiente paso propuesto

- Ampliar a 25-30 sitios (BIPAR + asociaciones nacionales + insurtechs tipo Clark, wefox).
- Añadir datos de registro oficial (DGSFP) para España.
- Producir: shortlist de 5 referencias + biblioteca de patrones con capturas anotadas.
