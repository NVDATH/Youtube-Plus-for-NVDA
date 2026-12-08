# YoutubePlus para NVDA

> YoutubePlus es un complemento para las personas que disfrutan usando YouTube pero encuentran que muchas funciones del sitio web son difíciles de usar — como leer los comentarios de los videos.
> Te traemos estas funciones a través de la interfaz de usuario de NVDA en un formato fácil de navegar, con soporte para atajos de teclado y totalmente personalizable — sin necesidad de manejar claves de API ni conectar ninguna cuenta personal al complemento.
> Puedes seguir tus canales favoritos y tener la certeza de que verás cada video de esos canales, sin que el algoritmo de YouTube los filtre.
> También ofrecemos un sistema de Favoritos para videos, canales, listas de reproducción, y una lista de seguimiento para guardar contenido que te interesa pero que aún no has tenido tiempo de ver.
> Hay una búsqueda de video integrada que muestra los resultados dentro de la misma interfaz de usuario utilizada en todo el complemento — no solo un cuadro de búsqueda que abre YouTube en un navegador.
> Se incluye una función de descarga para guardar videos o archivos de audio, aunque se ofrece como una comodidad más que como el enfoque principal. Si descargar es tu necesidad principal, existen otros complementos dedicados a esta función que quizás quieras explorar.
> Lo único que este complemento no hace es incrustar un reproductor de video. Creemos que el reproductor web de YouTube ya es lo suficientemente accesible por sí solo. Si aún lo encuentras insuficiente, puedes usar otros complementos como [browserNav](https://addonstore.nvaccess.org/?channel=stable&language=en&apiVersion=2025.3.2&addonId=browsernav) para mejorar la experiencia.

## Atajos de teclado y comandos

Este complemento usa un sistema de atajos por capas para evitar conflictos con otros complementos o comandos de NVDA.
Presiona **NVDA+Y** para entrar en el modo de comandos de YoutubePlus, y luego presiona una de las siguientes teclas para acceder a cada función o ventana.

**Nota:** Si el atajo principal (`NVDA+Y`) entra en conflicto con otro complemento, puedes cambiarlo desde `NVDA -> Preferencias -> Gestos de entrada...` en la categoría "YoutubePlus".

### Teclas disponibles en la capa de YoutubePlus

* a: (añadir a...) — Abre un submenú que te permite elegir dónde añadir el video o canal actual
* f: (abrir videos favoritos) — Abre la ventana de videos favoritos
* c: (abrir canales favoritos) — Abre la ventana de canales favoritos
* p: (abrir listas de reproducción favoritas) — Abre la ventana de listas de reproducción favoritas
* w: (mostrar lista de seguimiento) — Abre la ventana de la lista de seguimiento
* d: (descargar) — Te pregunta si deseas descargar como video o solo audio
* e: (buscar) — Abre la ventana de búsqueda de videos
* q: (búsqueda rápida) — Busca en YouTube inmediatamente usando el texto actualmente seleccionado, o el contenido del portapapeles si no hay nada seleccionado — sin abrir primero el diálogo de búsqueda
* control+h: (historial de búsqueda) — Abre la ventana de Favoritos directamente en la pestaña de Historial de Búsqueda
* i: (información) — Abre la ventana de detalles del video
* t: (mostrar marcas de tiempo) — Muestra marcas de tiempo o capítulos si están disponibles
* g: (obtener descripción de la miniatura) — Descarga la miniatura del video y la envía a la aplicación Be My Eyes para obtener una descripción en vivo
* m: (abrir gestión de suscripciones) — Abre la ventana de gestión de suscripciones
* s: (abrir feed de suscripciones) — Muestra videos de los canales que sigues
* u: (abrir administrador de perfiles de usuario) — Abre la ventana de gestión de perfiles de usuario
* l: (mostrar comentarios) — Muestra comentarios (detalles explicados abajo)
* shift+l: (detener monitoreo del chat en vivo) — Detiene el monitoreo del chat en vivo
* r: (alternar lectura automática del chat en vivo) — Activa/desactiva la lectura automática de los mensajes del chat en vivo entrantes (cuando se usa un perfil de voz, también detiene de inmediato la voz del chat)
* v: (mostrar chat en vivo) — Vuelve a abrir la ventana del chat en vivo si la cerraste mientras la transmisión seguía activa
* y: (abrir configuración de YoutubePlus) abre rápidamente la configuración de NVDA y enfoca la categoría YoutubePlus
* h: (ayuda) — Abre una ventana que enumera todos los atajos disponibles

**Nota:** Para los comandos que actúan directamente sobre un video, el complemento primero revisa la ventana del navegador que tienes abierta. Si hay una página de video de YouTube activa, usa la URL de ese video. Si no hay ninguna página de video abierta, revisa el portapapeles en busca de una URL de YouTube.

**En todas las listas del complemento:** presiona NVDA+Fin (NVDA+Shift+Fin con la distribución de teclado de portátil) para oír la posición de la fila actual, por ejemplo "23 de 67". Una celda cuyo texto es demasiado largo para mostrarse completo termina con "(más...)"; lee el texto completo en el cuadro de solo lectura junto a la lista.

## Detalles de funciones y comandos

### a: (añadir a...)

Este comando en la capa de YoutubePlus envía información del video o canal al destino seleccionado:

* Añadir a videos favoritos (v)
* Añadir a canales favoritos (c)
* Añadir a listas de reproducción favoritas (p)
* Suscribirse al canal (s)
* Añadir a la lista de seguimiento (w)

El complemento primero revisa la página del navegador que está abierta actualmente. Si es una página de video de YouTube, extrae la URL y la procesa según tu selección. Si la página no es un video de YouTube o no hay ningún navegador abierto, revisa el portapapeles en busca de una URL de YouTube.

La mayoría de los comandos funcionan con cualquier tipo de URL de YouTube, ya que el complemento puede derivar la información necesaria. Por ejemplo, si estás en una página de video y eliges "Añadir a canales favoritos," el complemento puede extraer automáticamente la URL del canal. Lo mismo aplica para suscribirse a un canal.

La única excepción son las listas de reproducción — debes tener abierta una página de lista de reproducción de YouTube, o tener copiada en el portapapeles una URL válida de una lista de reproducción de YouTube.

Cuando añades un video a **Videos favoritos** o a la **Lista de seguimiento** y has creado categorías en esa pestaña, un diálogo pregunta qué categoría usar; la última que usaste aparece preseleccionada. Marca **No volver a preguntar** para añadir siempre a la lista principal, como antes. La pregunta se puede volver a activar en la Configuración. Aparece en este menú, en el menú **Acción**, en la Acción rápida y en los botones **Añadir nuevo ... desde el portapapeles**, y nunca cuando no tienes categorías.

### d: (descargar video/audio)

Este comando abre un pequeño cuadro de diálogo que pregunta si deseas descargar el video o solo el audio. Puedes configurar el destino de la descarga, y ajustar la calidad/formato con más detalle, en la sección de [Configuración](#configuración).

**Las descargas de video requieren FFmpeg.** YouTube ya no ofrece la mayoría de los videos como un único archivo combinado de video y audio, por lo que combinar las transmisiones por separado requiere FFmpeg. YoutubePlus no incluye FFmpeg (para evitar que el complemento infle innecesariamente la configuración de NVDA de cada usuario) — si no se encuentra FFmpeg en tu sistema al descargar un video, y la herramienta `winget` de Windows está disponible, YoutubePlus te ofrecerá instalarlo automáticamente con una simple pregunta de Sí/No; una vez instalado, tu descarga continuará automáticamente sin necesidad de reiniciar NVDA. Si no se encuentra ni FFmpeg ni `winget`, se te informará y la descarga se cancelará de forma limpia.

Las descargas de solo audio no necesitan FFmpeg de forma predeterminada. Solo se requiere si has elegido un formato de audio distinto de "Mejor disponible (sin conversión)" en las opciones avanzadas de formato descritas abajo, ya que convertir a otro formato de audio también pasa por FFmpeg.

Ten en cuenta que la función de descarga se ofrece como una comodidad y puede tener limitaciones si se usa intensamente. Si necesitas descargar grandes cantidades de contenido de YouTube, se recomiendan otras herramientas dedicadas a esta función.

### e: (buscar)

Este comando abre una ventana de búsqueda de YouTube. Escribe tu consulta en el campo de búsqueda y presiona Enter para buscar de inmediato. También puedes usar Tab para ajustar la cantidad de resultados a mostrar — el complemento recuerda este valor para búsquedas futuras.

El campo de búsqueda es un cuadro combinado que recuerda tus búsquedas anteriores: presiona la flecha abajo (o Alt+Abajo) para desplegar una lista de palabras clave anteriores y elegir una en lugar de volver a escribirla.

Debajo del campo de consulta, cuatro filtros te permiten acotar los resultados, y se pueden combinar libremente (por ejemplo, listas de reproducción subidas este mes, ordenadas por número de visualizaciones):

* **Tipo de contenido:** Videos (predeterminado), Canales, o Listas de reproducción
* **Duración:** Cualquiera, Corta (menos de 4 minutos), Media (4-20 minutos), o Larga (más de 20 minutos)
* **Fecha de subida:** Cualquiera, Última hora, Hoy, Esta semana, Este mes, o Este año
* **Ordenar por:** Relevancia (predeterminado), Fecha de subida, o Número de visualizaciones

Los resultados se muestran en el mismo formato de [lista de videos](#lista-de-videos) usado en todo el complemento, no como una página web de YouTube. Un resultado de tipo Canales abre/copia su URL de canal y muestra un menú Acción reducido (sin descarga, comentarios, ni otras acciones exclusivas de video); un resultado de tipo Listas de reproducción se expande en su propia lista de videos, igual que una lista de reproducción favorita.

#### Buscar dentro de un canal

El campo **Dentro del canal** restringe la búsqueda a los propios videos de un solo canal en lugar de todo YouTube. Cuando está configurado, los cuatro filtros anteriores no aplican a la página de búsqueda propia de un canal y se ocultan.

Empieza a escribir el nombre de un canal y un desplegable sugiere canales de tu Historial de Búsqueda, Canales favoritos, y Canales suscritos. Si lo que escribiste no coincide con ninguno de esos (por ejemplo, un canal que nunca has buscado ni marcado como favorito), el complemento lo busca en YouTube y muestra un selector para que confirmes a qué canal te referías — nunca adivina en silencio. También puedes pegar directamente la URL de un canal en lugar de escribir un nombre.

También puedes abrir este diálogo ya con un canal preseleccionado: desde la pestaña Canal de la ventana de Favoritos, selecciona un canal y presiona el botón **Buscar en este canal...**.

#### q: (búsqueda rápida)

Una alternativa más rápida al diálogo de búsqueda anterior. Selecciona algún texto en cualquier aplicación (o ten una consulta copiada en el portapapeles si no hay nada seleccionado), luego presiona Q en la capa de YoutubePlus. El complemento busca en YouTube de inmediato usando ese texto y la cantidad de resultados guardada de tu última búsqueda — sin diálogo, sin pulsaciones de tecla adicionales.

#### Historial de búsqueda

Cada búsqueda que realizas — ya sea desde el diálogo de búsqueda o la búsqueda rápida — se guarda automáticamente, junto con los filtros usados (incluyendo un canal establecido mediante "Dentro del canal"). Presiona **Control+H** en la capa de YoutubePlus para ir directamente a la pestaña de Historial de Búsqueda en la ventana de Favoritos, donde puedes:

* Presionar Enter, o el botón **Buscar de nuevo**, para volver a ejecutar una búsqueda anterior con exactamente los mismos filtros (o el mismo canal, en una búsqueda restringida a un canal) — una entrada restringida a un canal se muestra en la lista como "palabra clave (en Nombre del Canal)" para que sea evidente de un vistazo
* Presionar **Nueva búsqueda (Alt+N)** para abrir el diálogo de búsqueda
* Presionar Delete, o el botón **Eliminar**, para eliminar una entrada individual
* Presionar el botón **Borrar todo** para borrar todo el historial

### i: (información del video)

Muestra los siguientes detalles del video actual:

* Título
* Canal
* Duración
* Fecha de subida
* Visualizaciones
* Me gusta
* Comentarios
* Descripción

### t: (marca de tiempo / capítulo)

Muestra la lista de marcas de tiempo o capítulos del video (si el creador incluyó esta información). Si el complemento indica "No se encontraron capítulos en este video," el video simplemente no tiene datos de capítulos.

Esta ventana ofrece más comodidad que leer los capítulos desde el navegador:

* Un campo de búsqueda para filtrar la lista de marcas de tiempo/capítulos — los resultados se actualizan al instante sin presionar Enter
* La lista completa se muestra con la descripción de cada sección primero, seguida de su posición temporal
* Un área de texto de solo lectura para leer descripciones largas de capítulos
* Un botón "Abrir capítulo" — o presiona Espacio o Enter — para saltar directamente a ese capítulo en el video
* Botón Copiar título (Alt+C) para copiar el nombre del capítulo
* Botón Copiar URL (Alt+U) para copiar la URL con la marca de tiempo de ese capítulo
* Botón Exportar (Alt+E) para guardar todos los datos de marcas de tiempo/capítulos como un archivo de texto

### g: (obtener descripción de la miniatura)

Descarga una imagen y la envía a la aplicación **Be My Eyes** para obtener una descripción en vivo, sin salir de NVDA. Este comando se adapta al contexto: describe la miniatura del video cuando estás en una página de video, el avatar del canal cuando estás en una página de canal, y la portada de la lista de reproducción cuando estás en una página de lista de reproducción — usando el mismo orden de detección de URL que el resto de comandos (primero la ventana del navegador activa, luego el portapapeles). También está disponible desde el menú Acción del video (solo miniaturas de video) y como una Acción rápida configurable (barra espaciadora).

El complemento siempre elige la imagen de mayor resolución que reporta yt-dlp, para que el archivo enviado a Be My Eyes sea siempre el mejor disponible.

También puedes describir el avatar de un canal o la portada de una lista de reproducción directamente desde la ventana de Favoritos, sin necesidad de tener esa página abierta — consulta los botones **Describir avatar** y **Describir portada** en [Favoritos](#favoritos) más abajo.

**Nota:** Esta función requiere que la aplicación [Be My Eyes](https://www.bemyeyes.com/) esté instalada por separado en tu sistema — el complemento no la instala ni la incluye. Si no está instalada, YoutubePlus te ofrecerá abrir su página en la Microsoft Store para que puedas instalarla al instante.

### Favoritos

Una ventana que muestra tus favoritos guardados, dividida en 5 pestañas por tipo:

* **Video:** Enumera tus videos guardados, organizados en categorías creadas por ti. Un árbol de categorías se ubica a la izquierda y la lista de videos de la categoría seleccionada a la derecha (ver [Categorías](#categorías-pestañas-video-y-lista-de-seguimiento) abajo). Incluye botones de Acción y Copiar para cada elemento (descritos abajo).
* **Canal:** Enumera tus canales guardados con un panel de descripción del canal. Incluye botones para abrir el canal, explorar su contenido por tipo, buscar dentro del canal, y describir su avatar mediante Be My Eyes (Alt+D).
* **Lista de reproducción:** Enumera tus listas de reproducción guardadas. Presiona Espacio, Enter o Alt+V para expandir todos los videos de una lista de reproducción. Incluye un botón Abrir en la web (Alt+W) y un botón Describir portada (Alt+D) para obtener una descripción de Be My Eyes de la imagen de portada de la lista de reproducción.
* **Lista de seguimiento:** Enumera tus videos guardados usando el mismo diseño de árbol de categorías + lista que la pestaña Video, con su propio conjunto independiente de categorías.
* **Historial de búsqueda:** Enumera cada búsqueda que has realizado, con opciones para volver a ejecutarla, eliminarla o borrar las entradas (ver [Historial de búsqueda](#historial-de-búsqueda) arriba).

#### Comandos de la ventana de Favoritos

* Presiona Control+1 a Control+5 para cambiar entre pestañas
* Presiona Control+Arriba/Abajo para reordenar pestañas
* Presiona Control+C (copiar), Control+X (cortar), o Control+V (pegar) para reordenar elementos
    * Videos favoritos y Lista de seguimiento admiten copiar y mover elementos entre sí, incluyendo elementos dentro de una categoría. Las pestañas Video y Lista de seguimiento mantienen cada una su propia lista de categorías separada, así que cuando un elemento se mueve entre ellas, se coloca en la categoría que esté seleccionada actualmente en la pestaña de destino. Canales favoritos y Listas de reproducción solo admiten mover elementos dentro de su propia lista.
* Presiona Alt+R o Delete para eliminar un elemento
* Presiona Alt+N para añadir un nuevo elemento desde el portapapeles — para las pestañas de canal y lista de reproducción, la URL debe coincidir con el tipo de pestaña
* Presiona **Alt+O (Ordenar...)** para abrir el diálogo de ordenación de la pestaña actual — ver [Ordenación](#ordenación) abajo
* El campo de búsqueda filtra los resultados al instante mientras escribes — no es necesario presionar Enter

#### Categorías (pestañas Video y Lista de Seguimiento)

Tanto la pestaña Video como la de Lista de Seguimiento te permiten organizar elementos en categorías propias, usando una vista de árbol a la izquierda, separada de la lista de elementos a la derecha. Cada pestaña mantiene sus propias categorías — crear una categoría en una no afecta a la otra. Siempre hay un nodo predeterminado para elementos sin categoría ("Videos" en la pestaña Video, "Lista de seguimiento" en la pestaña Lista de Seguimiento).

Con el foco en el árbol de categorías:

* Presiona **Control+=** para añadir una nueva categoría
* Presiona **F2** para renombrar la categoría seleccionada
* Presiona **Delete** para eliminar la categoría seleccionada — si todavía contiene elementos, se te preguntará si deseas moverlos al nodo predeterminado o eliminarlos junto con la categoría
* Presiona **Control+Mayús+Arriba** / **Control+Mayús+Abajo** para reordenar la categoría seleccionada
* Presiona Enter, o Tab, para mover el foco a la lista de elementos de esa categoría
* Haz clic derecho, o presiona la tecla Aplicación/Menú, para un menú contextual — su contenido depende de lo que esté seleccionado: un nodo de categoría muestra opciones de gestión de categorías (Añadir/Renombrar/Eliminar/Mover), mientras que el nodo predeterminado solo muestra Añadir categoría

Con el foco en la lista de elementos (lado derecho), haz clic derecho o presiona la tecla Aplicación/Menú para el mismo menú Acción usado en todo el complemento (Ver información, Comentarios, Descargar, Añadir a..., etc.) — separado del menú contextual de categorías del árbol.

Cortar, Copiar y Pegar en la lista de elementos funcionan como se describió arriba, y pegar siempre coloca los elementos en la categoría que esté seleccionada actualmente en el árbol.

#### Ordenación

El botón **Ordenar... (Alt+O)** está disponible en cualquier pestaña con una lista ordenable — incluyendo Video, Lista de seguimiento, y Historial de búsqueda. Abre un diálogo con:

* **Ordenar por:** el campo por el cual ordenar (Título, Canal, Duración, Fecha de subida, Fecha de adición — los campos varían ligeramente según la pestaña)
* **Ascendente / Descendente**
* **Ordenar solo la categoría actual:** cuando está activado, la ordenación solo reordena los elementos dentro de la categoría actualmente seleccionada en el árbol, dejando intactas todas las demás categorías. Desactivado de forma predeterminada, lo que significa que la ordenación se aplica a todas las categorías a la vez.
* **Aplicar permanentemente (guardar en archivo):** cuando está activado, el nuevo orden se escribe en el disco de inmediato. Cuando está desactivado, la ordenación es temporal — cambia lo que ves en este momento, pero se revierte la próxima vez que la lista se recargue o busques algo.
* **Borrar ordenación:** descarta cualquier ordenación temporal y restaura el orden guardado en el disco.

#### Lista de videos

En las pestañas de video y lista de seguimiento, así como en cualquier otra vista que muestre una lista de videos, encontrarás los botones **Acción...** y **Copiar...**. Estos son controles estándar en todas las vistas de listas de videos, y el feed de suscripciones añade una opción adicional de "Cancelar suscripción a este canal".

Presiona Enter en cualquier elemento para abrir el video en tu navegador, o presiona la barra espaciadora para ejecutar la Acción rápida que puedes configurar desde [Configuración](#configuración).

##### Botón Acción

Presiona Alt+A para abrir el menú Acción, que incluye:

* Ver información del video... (i)
* Ver comentarios / repetición... (c)
* Ver capítulos/marcas de tiempo... (t)
* Obtener descripción de la miniatura (Be My Eyes)... (g)
* Descargar video (d)
* Descargar audio (a)
* Añadir a videos favoritos (f)
* Añadir a canales favoritos (f)
* Añadir a la lista de seguimiento (w)
* Abrir video en el navegador (b)
* Abrir canal en el navegador (h)
* Mostrar videos del canal (v)
* Mostrar Shorts del canal (s)
* Mostrar transmisiones en vivo del canal (l)
* Mostrar listas de reproducción del canal (l)
* Mostrar pódcasts del canal (p)

##### Botón Copiar

Presiona Alt+C para abrir el menú Copiar, que incluye:

* Copiar título (t)
* Copiar URL del video (u)
* Copiar nombre del canal (c)
* Copiar URL del canal (h)
* Copiar resumen (s)

### Feed de suscripciones

Una ventana que muestra videos de los canales que sigues dentro del complemento. Esto es independiente de las suscripciones de tu cuenta de YouTube — no se requiere vincular ninguna cuenta ni datos personales.

A diferencia de la ventana de Favoritos, esta vista usa pestañas estándar divididas por tipo de contenido:

* **Todos:** Todos los tipos de contenido combinados
* **Video:** Solo videos normales
* **Shorts:** Solo videos cortos
* **En vivo:** Transmisiones en vivo y repeticiones de transmisiones en vivo

Además de estas categorías predeterminadas, puedes crear categorías personalizadas y configurar qué canales aparecen en cada una.

#### Comandos del feed de suscripciones

* Presiona Control+1 a Control+0 para saltar a una pestaña de categoría (hasta 10 categorías)
* Presiona Control+Arriba/Abajo para reordenar categorías, igual que en la ventana de Favoritos
* Presiona F2 para renombrar una categoría (excepto las 4 categorías predeterminadas)
* Presiona Control+= para añadir una nueva categoría
* Presiona Control+- para eliminar una categoría (excepto las 4 categorías predeterminadas)
* Accede a los botones Acción y Copiar de cada video, o presiona Enter para abrirlo en un navegador
* Presiona Delete o Alt+S para marcar un video como visto — se eliminará de la lista
* Presiona Control+Delete para marcar todos los videos de la pestaña actual como vistos

Botones adicionales en esta ventana:

* **Marcar como visto (Alt+S)** — elimina el video de la lista; la tecla Delete también funciona
* **Añadir nueva suscripción desde la URL del portapapeles (Alt+N)** — se suscribe a un canal usando la URL copiada en el portapapeles
* **Actualizar feed (Alt+U)** — activa manualmente una actualización para todos los canales suscritos; el complemento también se actualiza automáticamente al iniciar NVDA de forma predeterminada. Cuando una actualización termina con la ventana abierta, las listas se refrescan en el mismo lugar: el foco se mantiene en el mismo video en cada pestaña (o pasa al siguiente si el video fue marcado como visto) y NVDA no vuelve a leer la fila.
* **Más... (Alt+M)** — abre un submenú con opciones adicionales:
    * Marcar todos los de la pestaña actual como vistos (Ctrl+Delete) (a)
    * Mostrar todos los videos (incluidos los vistos) (v) — alterna entre mostrar solo los no vistos y mostrar todos los videos; la configuración se guarda automáticamente
    * Gestionar suscripciones... (m)
    * Añadir nueva categoría... Ctrl+= (c)
    * Renombrar categoría actual... F2 (r)
    * Eliminar categoría actual... Ctrl+-
    * Borrar todos los videos del feed... — elimina todos los videos de la base de datos sin eliminar tus suscripciones; útil si la base de datos crece demasiado y afecta el rendimiento de NVDA

### Gestionar suscripciones

Esta ventana muestra todos los canales a los que estás suscrito. La primera sección es la lista de canales, seguida de opciones de gestión para cada canal:

* **Filtrar por categoría** — filtra la lista de canales por categoría; por defecto es "Todos"
* **Asignar a categorías** — elige en qué categorías debe aparecer el contenido de este canal
* **Tipos de contenido que obtener** — elige qué tipos de contenido actualizar para este canal (Videos, Shorts, En vivo); útil para canales que solo publican ciertos tipos
* **Ver contenido... (Alt+C)** — explora el contenido del canal, igual que el botón Acción
* **Suscribirse a un nuevo canal desde el portapapeles... (Alt+N)** — se suscribe a un nuevo canal usando la URL del portapapeles
* **Cancelar suscripción a este canal (Alt+U)** — elimina el canal de tus suscripciones
* **Guardar cambios** — **importante:** debes presionar esto antes de cerrar la ventana, o tus cambios no se guardarán

### Administrador de perfiles de usuario

Esta ventana gestiona tus perfiles de usuario. El complemento viene con un perfil "predeterminado". Puedes añadir, eliminar o renombrar perfiles aquí. Para cambiar entre perfiles, ve al panel de Configuración del complemento.

En esta ventana:

* Presiona F2 para renombrar el perfil seleccionado
* Presiona Delete para eliminar el perfil seleccionado

**Nota:** Eliminar un perfil borra permanentemente todos los datos asociados con él. Cualquier video, canal o suscripción guardados en ese perfil se perderán.

### l: (mostrar comentarios)

Hay tres tipos de comentarios en los videos de YouTube:

* **Comentario** — comentarios estándar de espectadores en videos normales
* **Chat en vivo** — mensajes enviados durante una transmisión en vivo
* **Repetición del chat en vivo** — el chat en vivo grabado de un video que se transmitió anteriormente, si el dueño del canal no lo ha eliminado

YoutubePlus admite el acceso a los tres tipos a través de este comando.

#### Chat en vivo de...

Para videos actualmente en vivo, presiona L y el complemento abrirá una nueva ventana mostrando los mensajes del chat entrantes. Solo se muestran los mensajes recibidos después de activar el comando — los mensajes anteriores no se capturan.

Puedes cerrar esta ventana y volver a abrirla más tarde con el comando V en la capa de YoutubePlus, siempre que la transmisión siga activa y no se haya reiniciado NVDA.

Presionar L de nuevo en la transmisión que ya se está monitoreando no reinicia nada: simplemente vuelve a abrir la ventana del chat en vivo (o la trae al frente si ya está abierta). Si presionas L en una transmisión en vivo distinta mientras se monitorea otra, el complemento te pide confirmar el cambio y luego pregunta si deseas guardar el chat recopilado hasta ahora antes de reemplazarlo.

Usa el comando R para alternar si NVDA lee los mensajes nuevos en voz alta a medida que llegan. Esto funciona bien para transmisiones con mensajes poco frecuentes. Para transmisiones con mucho volumen, puede ser más fácil desactivar la lectura automática y desplazarte por la ventana manualmente.

Presiona Shift+L para detener el monitoreo del chat del video actual.

Cinco configuraciones afectan directamente esta función:

- **Leer automáticamente los mensajes entrantes del chat en vivo:** cuando está activado, NVDA lee los mensajes nuevos en voz alta de inmediato — la misma función que el comando R, pero guardada como preferencia predeterminada.
- **Perfil de voz:** lee los mensajes entrantes del chat en vivo con los ajustes de voz de uno de tus perfiles de configuración de NVDA, por ejemplo con un sintetizador distinto. Solo está disponible cuando la lectura automática está activada. Detalles abajo.
- **Sonidos de alerta para el chat en vivo:** reproduce un sonido cuando llega un Super Chat, un Super Sticker o un nuevo miembro. Funciona tanto si la lectura automática está activada como si no. Detalles abajo.
- **Intervalo de actualización del chat en vivo:** con qué frecuencia (en segundos) el complemento revisa si hay mensajes nuevos. El valor predeterminado es 5 segundos.
- **Límite del historial de mensajes:** el número máximo de mensajes almacenados en memoria durante una sesión. La ventana de chat en vivo solo muestra los mensajes más recientes hasta este límite (predeterminado: 50,000, hasta 200,000). El complemento conserva todos los mensajes en segundo plano para exportación, hasta un máximo de 200,000, para evitar un uso excesivo de memoria.

Cuando una transmisión termina — o el complemento detecta que ha terminado — aparecerá automáticamente un diálogo preguntando si deseas exportar todos los mensajes recopilados. Presiona Sí para guardar el historial del chat como archivo.

##### Perfil de voz

La opción Perfil de voz permite que el chat en vivo se lea con una voz distinta de la que NVDA usa para todo lo demás, por ejemplo con un sintetizador diferente como SAPI 5. Para usarla, crea un perfil en NVDA (menú NVDA -> Perfiles de configuración...) con el sintetizador y los ajustes de voz que quieras para el chat, y luego elige ese perfil en la configuración de YoutubePlus. El perfil solo se usa como fuente de ajustes de voz: nunca se activa, y todo lo demás que dice NVDA conserva tu voz normal. Elige "(Ninguno, mantener la voz actual)" para desactivar esta opción.

El chat lo lee un sintetizador independiente que se ejecuta junto a NVDA, como un contenido multimedia que suena en segundo plano. Pulsar teclas, moverte por la pantalla o cualquier cosa que diga NVDA no lo pausa, interrumpe ni cancela, y ambas voces pueden oírse al mismo tiempo, así que elige una voz claramente distinta para el chat. Presiona R en la capa de YoutubePlus para detenerlo de inmediato.

Los mensajes se leen uno tras otro. En transmisiones donde el chat llega más rápido de lo que se puede leer, solo se leen los mensajes en espera más recientes (los 20 mensajes ordinarios más recientes); todos los mensajes permanecen en la ventana del chat en vivo y en el chat exportado. Los Super Chats, Super Stickers y nuevos miembros se leen antes que los mensajes ordinarios y se conservan cuando se omiten otros. Si el modo de voz de NVDA está en desactivado, pitidos o bajo demanda, el chat no se lee en voz alta (sigue apareciendo en la ventana del chat en vivo y en una línea braille).

##### Sonidos de alerta

Los eventos de Super Chat, Super Sticker y Nuevo miembro (alguien que se une como miembro del canal) pueden reproducir cada uno su propio sonido al llegar. Elige cuáles en la configuración. Los sonidos son los archivos `superchat.wav`, `supersticker.wav` y `membership.wav` de la carpeta `sounds` del complemento; si falta un archivo, se reproduce un pitido en su lugar. Las alertas suenan tanto si la lectura automática está activada como si no, de modo que puedes oír las alertas sin escuchar cada mensaje. Cuando varios eventos del mismo tipo llegan juntos, el sonido se reproduce una sola vez.

Estos eventos aparecen en la ventana del chat en vivo como los demás mensajes, con la etiqueta *Super Chat*, *Super Sticker* o *Nuevo miembro*, y se incluyen en el chat exportado.

Cuando la lectura automática está **desactivada**, el mensaje que provocó una alerta se lee en voz alta justo después del sonido, con el perfil de voz si elegiste uno, de modo que una alerta nunca sea un sonido misterioso. Cuando la lectura automática está activada, todos los mensajes ya se leen, así que no se añade nada.

##### Problemas conocidos

- El perfil de voz inicia un segundo sintetizador junto al propio de NVDA. Si no se puede iniciar, oirás un mensaje y el chat se leerá con la voz actual. Es posible que algunos sintetizadores no admitan ejecutar una segunda instancia.
- No se recomienda usar el mismo controlador de sintetizador para NVDA y para la voz del chat (por ejemplo, Vocalizer para ambos). Algunos controladores comparten su motor entre instancias, y en transmisiones con un chat muy rápido las dos voces pueden interferir entre sí: la voz del chat puede quedarse en silencio, o la propia voz de NVDA puede verse afectada. El complemento intenta reiniciar la voz del chat por sí solo. Si sigue en silencio, presiona R dos veces (desactivar y volver a activar); si la voz de NVDA se ve afectada, reinicia NVDA. Elegir un sintetizador distinto para el perfil del chat evita este problema.
- Las transmisiones con un chat muy rápido no se han probado a fondo. Si NVDA deja de responder en una transmisión así, desactiva el perfil de voz, o desactiva la lectura automática y lee los mensajes en la ventana del chat en vivo.

#### Comentarios / repetición del chat en vivo

Para videos subidos normalmente o transmisiones archivadas, puedes acceder a los comentarios de la misma manera. Si tanto la repetición del chat en vivo como los comentarios estándar están disponibles, un diálogo te preguntará cuál deseas cargar.

No hay límite en la cantidad de comentarios mostrados, aunque la carga puede tardar en videos con muchos comentarios.

Los comentarios se muestran con los comentarios fijados primero, seguidos de todos los demás en el orden de clasificación configurado en Configuración (más recientes primero o más antiguos primero).

#### Secciones de la ventana de comentarios

* **Campo de búsqueda** — escribe para filtrar comentarios; los resultados se actualizan al instante
* **Cuadro combinado de filtro** — selecciona una opción de filtro (el complemento rellena el campo de búsqueda automáticamente):
    * Sin filtro — predeterminado; muestra todos los comentarios
    * Filtrar por el autor seleccionado — muestra solo los comentarios del comentarista seleccionado
    * Mostrar solo Super Chats
    * Mostrar solo Super Stickers
    * Mostrar solo Super Thanks
* **Lista de comentarios** — muestra el nombre del comentarista seguido de su mensaje
* **Área de texto de solo lectura** — desplázate por el texto completo del comentario seleccionado, útil cuando un comentario es demasiado largo para mostrarse completo en la lista
* **Botón Copiar (Alt+C o Ctrl+C)** — copia el comentario seleccionado
* **Botón Exportar (Alt+E)** — guarda todos los comentarios como un archivo de texto en la carpeta establecida en Configuración
* **Campo de monto total pagado** — se muestra solo para repeticiones de chat en vivo; muestra el total de donaciones de los espectadores durante la transmisión

## Configuración

Accede a la configuración a través de `NVDA -> Preferencias -> Configuración...` y selecciona la categoría **"YoutubePlus"**.

- **Perfil activo:** Selecciona el perfil a usar. Se requiere reiniciar después de cambiar de perfil.
- **Botón Gestionar perfiles:** Abre la ventana del Administrador de perfiles de usuario.
- **Acción rápida (barra espaciadora):** Elige qué hace la tecla Espacio en las ventanas de listas de video. Están disponibles todas las opciones del menú Acción.
- **Modo de notificación:** Elige cómo el complemento señala la actividad en segundo plano:
  - *Pitido:* Tonos de pitido cortos
  - *Sonido:* Efecto de audio
  - *Silencioso:* Sin notificación de audio (las respuestas habladas siguen ocurriendo)
- **Orden de clasificación predeterminado:** Elige si las listas (comentarios, videos del canal) se ordenan **Más recientes primero** o **Más antiguos primero**.
- **Elementos que obtener:** Cuántos elementos obtener por tipo de contenido al explorar un canal, y para las actualizaciones del feed de suscripciones. Predeterminado: 20.
- **Tipos de contenido predeterminados:** Elige qué tipos de contenido obtener para los canales recién suscritos: Videos, Shorts, y/o En vivo.
- **Intervalo de actualización en segundo plano:** Con qué frecuencia el complemento revisa si hay contenido nuevo de los canales suscritos. Se puede desactivar o configurar de 15 minutos a 24 horas. El complemento también se actualiza automáticamente en cada inicio de NVDA de forma predeterminada.
- **Preguntar qué categoría usar al añadir un video a favoritos o a la lista de seguimiento:** Cuando está activado (el valor predeterminado), al añadir un video a Videos favoritos o a la Lista de seguimiento se pregunta la categoría si tienes categorías. La opción **No volver a preguntar** del diálogo desactiva esta casilla.
- **Leer automáticamente los mensajes entrantes del chat en vivo:** cuando está activado, NVDA lee los mensajes de chat nuevos en voz alta a medida que llegan.
- **Perfil de voz:** Elige uno de tus perfiles de configuración de NVDA para leer los mensajes entrantes del chat en vivo. Solo los mensajes del chat en vivo usan los ajustes de voz de ese perfil (sintetizador, voz, velocidad, tono, volumen); todo lo demás que dice NVDA conserva tu voz normal, y el perfil nunca se activa globalmente. El chat lo lee un sintetizador independiente, por lo que el perfil puede usar un sintetizador distinto del de NVDA, y pulsar teclas o cualquier cosa que diga NVDA no lo interrumpe. Elige "(Ninguno, mantener la voz actual)" para desactivar esta opción. Solo está disponible cuando la lectura automática está activada. También se usa para leer el mensaje de una alerta sonora cuando la lectura automática está desactivada.
- **Sonidos de alerta para el chat en vivo:** Elige qué eventos del chat en vivo reproducen un sonido al llegar: Super Chat, Super Sticker y Nuevo miembro. Funciona tanto si la lectura automática está activada como si no. Cuando la lectura automática está desactivada, el mensaje que provocó la alerta se lee en voz alta después del sonido.
- **Intervalo de actualización del chat en vivo:** Con qué frecuencia (en segundos) el complemento revisa si hay mensajes nuevos. Predeterminado: 5 segundos.
- **Límite del historial de mensajes:** Número máximo de mensajes de chat almacenados en memoria durante una sesión. Predeterminado: 50,000; hasta 200,000.
- **Formato de subtítulos predeterminado:** Formato de archivo de subtítulos para las descargas: SRT, VTT, TTML, o TXT (texto plano sin marcas de tiempo)
- **Opciones de calidad y formato de descarga (Alt+D):** Una sección plegable (contraída de forma predeterminada — presiona Alt+D en cualquier parte de la página de Configuración, o actívala directamente, para expandirla/contraerla) que contiene:
  - *Calidad de video preferida:* La mejor disponible, o un límite de resolución desde 2160p hasta 360p.
  - *Contenedor de video preferido:* MP4, MKV o WebM.
  - *Calidad de audio preferida (al convertir):* La mejor disponible, o una tasa de bits desde 320 hasta 96 kbps. Solo aplica cuando el formato de audio de abajo no es "Mejor disponible."
  - *Formato de audio preferido:* Mejor disponible (sin conversión, la opción predeterminada — descarga el formato que YouTube ya ofrece, sin necesitar FFmpeg), o convertir a MP3, WAV, M4A/AAC, FLAC, Opus o Vorbis (OGG) — cualquiera de estas conversiones requiere FFmpeg, igual que las descargas de video.
- **Método de cookies (experimental):** Elige de dónde toma las cookies el complemento, lo que puede resolver el error "Inicia sesión para confirmar que no eres un robot" y te permite acceder a videos que requieren tu cuenta (por ejemplo, tus propios videos privados). Opciones: *No usar cookies* (predeterminado), *Firefox (todos los contenedores)* y *Firefox (solo cookies fuera de contenedores)*. Usa la última si tienes varios contenedores de Firefox con cookies de YouTube y el inicio de sesión falla. Solo se ofrece Firefox porque las cookies de los navegadores basados en Chrome no se pueden leer de forma fiable. Inicia sesión en YouTube en Firefox primero.
  - **Verificar cookies:** Comprueba el método seleccionado sin guardarlo: informa cuántas cookies se encontraron, si hay cookies de inicio de sesión de YouTube y cualquier mensaje de yt-dlp. Presiona Aplicar para usar el método.
- **Ruta de la carpeta predeterminada de descarga y exportación:** La carpeta de destino para los videos/audio descargados y el chat exportado.
- **Crear copia de seguridad de los datos ahora:** Respalda manualmente todos los datos del perfil activo. El complemento también realiza una copia de seguridad diaria automática en segundo plano.
- **Restaurar datos desde una copia de seguridad:** Muestra una lista de las copias de seguridad disponibles (hasta los últimos 5 días) para que puedas elegir desde qué fecha restaurar.

## Información adicional

Este complemento depende de dos bibliotecas principales: [pytchat](https://pypi.org/project/pytchat/) para el monitoreo del chat en vivo, y [yt-dlp](https://pypi.org/project/yt-dlp/) para todo el resto del acceso a datos de YouTube. Extendemos nuestro sincero agradecimiento a los desarrolladores de ambas bibliotecas.

### Sobre yt-dlp

[yt-dlp](https://github.com/yt-dlp/yt-dlp) es una de las herramientas de código abierto más poderosas para descargar video y audio de sitios web de todo el mundo — soportando más de 1,000 sitios, no solo YouTube. Es gratuito, de código abierto, y mantenido activamente por una comunidad global, sin anuncios ni malware a diferencia de muchas herramientas de descarga basadas en navegador.

YouTube ahora requiere un entorno de ejecución de JavaScript y el componente yt-dlp-ejs para preparar los formatos de descarga de video y audio. El complemento incluye ambos (el entorno QuickJS y yt-dlp-ejs) y los usa para las descargas. Los comandos que solo leen detalles (información del video, comentarios, capítulos) omiten este paso, lo que los mantiene rápidos.

Dicho esto, ten en cuenta las siguientes pautas de uso:

1. **Uso legítimo:** Evita obtener grandes cantidades de datos o enviar solicitudes repetidas en poco tiempo. YouTube puede detectar actividad inusual y restringir temporalmente el acceso desde tu dirección IP.
2. **Derechos de autor y privacidad:** Cualquier dato o contenido obtenido debe ser solo para visualización o análisis personal. Por favor respeta los Términos de Servicio de cada plataforma y no uses los datos de manera que infrinja derechos de autor.
3. **Responsabilidad:** Eres responsable de cómo uses este software. El desarrollador del complemento solo proporciona la interfaz para acceder a los datos de YouTube a través de la biblioteca yt-dlp.

**Consejo:** Si necesitas procesar grandes cantidades de datos, espacía tus solicitudes para mantener la estabilidad de la conexión y evitar restricciones de acceso.
