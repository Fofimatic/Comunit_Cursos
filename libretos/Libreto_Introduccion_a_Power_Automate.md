# Libreto — Introduccion a Power Automate

**Duracion total:** 60 min  |  **Publico:** Analistas y lideres de procesos con experiencia basica en Office 365.

**Objetivo:** Que los participantes identifiquen casos reales donde Power Automate reemplaza tareas manuales y construyan su primer flujo end-to-end.

> Identidad de marca: ComunIT — tono consultivo, empatico y orientado a soluciones reales. Lenguaje claro, sin jerga innecesaria, con ejemplos aplicables al trabajo del participante.

---

## Diapositiva 1 — Portada (5 min)

**Se muestra:** Titulo del curso: *Introduccion a Power Automate*.

**Guion:**
> Buenos dias / buenas tardes. Bienvenidos a la sesion *Introduccion a Power Automate*. Soy [nombre del facilitador]. Hoy el objetivo es claro: Que los participantes identifiquen casos reales donde Power Automate reemplaza tareas manuales y construyan su primer flujo end-to-end. Antes de comenzar, les pido un minuto para revisar la agenda y las reglas que haran esta sesion mas productiva para todos.

## Diapositiva 2 — Agenda (10 min)

**Se muestra:**
- Introduccion a Power Automate — 5 min
- Reglas de la capacitacion — 10 min
- ¿Que es Power Automate y por que importa? — 13 min
- Construir el primer flujo: del correo a Teams — 13 min
- Buenas practicas y proximos pasos — 13 min
- Cierre y preguntas — 5 min

**Guion:**
> Esta es la ruta que vamos a seguir. Cada bloque tiene un tiempo asignado para respetar su agenda. Si en algun momento necesitan una pausa o quieren profundizar un tema, lo coordinamos. Recuerden: esta sesion es para ustedes, asi que participen con preguntas cuando algo no quede claro.

## Diapositiva 3 — Reglas de la capacitacion (estatica)

**Se muestra:** Busca un cafe o agua, sigue los ejemplos (aprendemos haciendo), lo que no entiendas coméntalo.

**Guion:**
> Tres reglas simples: primero, estan en su casa / oficina, asi que tengan un cafe o agua a la mano. Segundo, vamos a usar metodologia andragogica — aprendemos haciendo, siguiendo ejemplos reales. Y tercero, si algo no queda claro, comentenlo al instante; no hay preguntas tontas.

## Diapositiva 4 — ¿Que es Power Automate y por que importa? (13 min)

**Se muestra:**
- Definicion sencilla: un orquestador de tareas repetitivas.
- Tipos de flujos: automatizados, instantaneos, programados y de procesos de negocio.
- Ejemplos reales en ComunIT: aprobaciones, notificaciones, integracion con SharePoint.
- *(Imagen sugerida: Captura del portal make.powerautomate.com)*

**Guion:**
> Vamos a empezar por lo basico. Power Automate es, en terminos simples, un orquestador: cuando pasa X, ejecuta Y. Lo importante no es la herramienta, es el tipo de problema que resuelve. Piensen en esa tarea que hacen todos los lunes y les toma una hora — ese es el candidato perfecto.
>
> Hay cuatro familias de flujos que vamos a usar: automatizados (responden a eventos), instantaneos (se disparan con un boton), programados (corren en un horario) y de procesos de negocio (guian a una persona paso a paso).
>
> En ComunIT lo usamos para aprobaciones, alertas y para pegar sistemas que no hablan entre si. Vamos a ver un ejemplo concreto en la siguiente diapositiva.

## Diapositiva 5 — Construir el primer flujo: del correo a Teams (13 min)

**Se muestra:**
- Trigger: llega un correo con asunto especifico.
- Condicion: el remitente es del dominio del cliente.
- Accion: enviar mensaje a un canal de Teams con los datos clave.
- Ejecutar, probar y revisar el historial de ejecuciones.
- *(Imagen sugerida: Diagrama del flujo correo -> condicion -> Teams)*

**Guion:**
> Ahora lo vamos a hacer juntos. Abran el portal. El flujo que vamos a construir tiene tres piezas: un disparador, una condicion y una accion.
>
> Disparador: 'cuando llegue un correo nuevo'. Condicion: 'si el remitente termina en @cliente.com'. Accion: 'publicar un mensaje en el canal de Ventas de Teams'. Denle construir, prueben con un correo real y revisen el historial. Si algo falla, ahi aparece el detalle — ese panel es su mejor amigo.

## Diapositiva 6 — Buenas practicas y proximos pasos (13 min)

**Se muestra:**
- Nombrar los flujos con un patron (area_proceso_version).
- Documentar el proposito en la descripcion del flujo.
- Separar entornos: pruebas vs produccion.
- Monitorear fallos con alertas por correo.

**Guion:**
> Antes de cerrar, tres consejos que les van a evitar dolores de cabeza. Primero, nombren los flujos con un estandar — cuando tengan 30, van a agradecerselo. Segundo, cualquier flujo que importe va a produccion solo despues de probarse en un entorno aparte. Y tercero, activen alertas: si algo falla a las 3am, prefieren enterarse por correo, no por el jefe.

## Diapositiva 7 — Cierre y contacto (estatica)

**Se muestra:** Datos de contacto ComunIT (ventas@comunit.co, +57 300 876 9660, 604 444 93 58).

**Guion:**
> Hoy vieron que automatizar no es magia — es identificar el patron y conectar las piezas correctas. La primera automatizacion siempre es la mas dificil; la decima ya es natural. Gracias por su tiempo. Si tienen dudas despues de la sesion, aqui estan los canales de ComunIT para seguir acompanandolos.

**Preguntas de cierre sugeridas:**
- ¿Que proceso de su semana seria el primer candidato a automatizar?
- ¿Que les genera dudas sobre llevarlo a produccion?
