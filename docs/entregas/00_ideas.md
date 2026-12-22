# Ideas posibles para proyecto
Las siguientes ideas no estan ordenadas por ningun tipo de preferencia

## Idea 1
### Huella Plus
Huella+ es una plataforma de intermediación para buscar financiación de tratamientos veterinarios mediante una solicitud y una cascada de entidades colaboradoras. La financiera evalúa y concede el préstamo; la familia revisa la oferta y decide si la acepta.
### Problema y usuario
Las familias pueden necesitar pagar tratamientos que no cubre su seguro o para los que no disponen de liquidez. Actualmente recurren a ahorros, familiares, pagos acordados con la clínica o préstamos solicitados por separado. Los usuarios serían familias y clínicas; la idea nace de la experiencia de Nerea con las lesiones previas de su perro Enzo.
### Uso y valor
Una familia incorpora el presupuesto veterinario y completa su solicitud. El sistema consulta entidades según condiciones y requisitos definidos; ante un rechazo definitivo continúa con la siguiente. La familia recibe una oferta con cuota, plazo y coste total, y la clínica consulta el estado. Se busca reducir gestiones y espera, manteniendo la decisión del cliente.
### Datos
Necesitamos presupuestos e importes, plazos, variables económicas autorizadas, condiciones de entidades, respuestas, tiempos y estados de pago. Las fuentes candidatas son clínicas, financieras e intermediarios multientidad; no hay acuerdos ni históricos confirmados. INE y UCI servirían para explorar contexto y datos académicos compatibles. Utilizaremos datos seudonimizados y accesos diferenciados. Si faltan históricos, generaremos solicitudes y respuestas ficticias identificadas como simulación, sin atribuirles validez en clientes reales.
### Primera versión o MVP
El MVP permitirá cargar un presupuesto, completar una solicitud de prueba, ejecutar una cascada con tres entidades ficticias y consultar estados y ofertas simuladas. Mostraremos el recorrido de una familia y la vista de la clínica. Quedarán fuera la contratación real, el desembolso y la amortización efectiva. Empezaremos validando datos y estados; después construiremos el flujo y lo probaremos con usuarios.
### Viabilidad y dudas
La principal incertidumbre es conseguir acuerdos de integración y datos reales de solicitudes aprobadas y rechazadas. Entrevistaremos a clínicas y familias y revisaremos una muestra antes de comprometer un modelo predictivo. La simulación demuestra el funcionamiento del proceso, pero no garantiza financiación ni sustituye la muestra real exigida en fases posteriores del máster.

## Idea 2
### Nexo Legal para abogados y pequeños despachos
Nexo Legal es una aplicación para abogados autónomos y pequeños despachos que reúne expedientes, documentos, comunicaciones y tareas. Su núcleo es una IA jurídica orientada al derecho aplicable en España, que ayuda a consultar fuentes, analizar documentación, preparar borradores y proponer automatizaciones adaptadas al trabajo del profesional.
### Problema y usuario
La información de un asunto se reparte entre correo, WhatsApp, carpetas y notas. El abogado debe reconstruir el contexto, identificar documentos pendientes y coordinar actuaciones mediante búsquedas y comprobaciones manuales. Los usuarios serían abogados y personal autorizado del despacho; el objetivo es reducir carga administrativa y facilitar una atención al cliente más informada.
### Uso y valor
Un cliente envía mensajes y documentos sobre un asunto. El sistema propone asociarlos a su expediente y solicita confirmación si hay dudas. El abogado pide un resumen con enlaces al origen, comprueba lo que falta y obtiene un borrador de respuesta y tareas propuestas. Puede aprobar un seguimiento recurrente. Así dispone del contexto y del siguiente paso desde un mismo entorno, conservando la revisión de escritos y acciones.
### Datos
Necesitamos documentos, mensajes, fechas, adjuntos, identificadores de expediente, responsables y estados de tareas; también consultas con respuestas y fuentes revisadas por abogados. Como fuentes candidatas: legislación del BOE, jurisprudencia obtenida por vías compatibles con su reutilización y muestras autorizadas de despachos. Registraremos materia, territorio, fecha y versión de cada fuente. Falta confirmar colaboraciones, acceso a muestras y condiciones de uso. Los datos privados tendrán acceso por despacho y expediente, minimización y seudonimización para el estudio. Si faltan casos, crearemos expedientes y conversaciones ficticios revisados por profesionales; servirán para probar el flujo, sin demostrar rendimiento real.
### Primera versión o MVP
Una primera versión con expedientes, importación de mensajes y documentos, tareas revisables y chat en una materia jurídica por concretar con abogados. Mostraremos el recorrido desde una comunicación hasta un resumen y un borrador fundamentados. Utilizaremos un modelo existente con recuperación de fuentes y documentos autorizados antes de responder, técnica conocida como RAG. Primero prepararemos una muestra; después construiremos el flujo y lo evaluaremos. Quedarán para ampliaciones las conexiones completas con correo y WhatsApp Business, la cobertura de más materias y el cálculo automático de plazos procesales. Los envíos requerirán aprobación profesional.
### Viabilidad y dudas
La principal dificultad es conseguir datos representativos y respuestas fiables, actualizadas y vinculadas al expediente correcto. Necesitamos comprobar la utilidad con abogados y concretar costes e integraciones. Compararemos búsquedas y revisión manual con el prototipo, midiendo tiempo, aciertos al asociar mensajes, pertinencia de fuentes, citas verificables y omisiones. Separaremos expedientes de prueba de los usados para ajustar el sistema. La IA señalará información insuficiente y el abogado validará los resultados antes de utilizarlos.
## Idea 3
### NexoWatt integrado en un banco
NexoWatt sería una funcionalidad bancaria que detecta cambios en recibos de energía y ofrece ayuda para revisar facturas y valorar medidas de ahorro. Parte de una idea que Nerea publicó tiempo atrás en LinkedIn, tras explorar una herramienta de su aplicación de Santander.
### Problema y usuario
El usuario es un cliente que paga electricidad o gas desde su cuenta y necesita entender por qué aumenta su gasto. Actualmente revisa facturas por iniciativa propia, contacta con su compañía o consulta comparadores. El banco sería el cliente empresarial y el canal de acceso; el servicio acercaría el análisis al momento en que aparece un cambio relevante.
### Uso y valor
Un cargo pasa de 180 a 230 euros y el cliente recibe una invitación a revisarlo. Si acepta, aporta facturas comparables y confirma los campos extraídos. Recibe una explicación sobre días facturados, consumo o precios, y puede guardar una actuación para seguir sus resultados. El aumento del cargo no se interpreta automáticamente como mayor consumo.
### Datos
Necesitamos fecha, importe y concepto de los cargos; periodos, kWh, precios y conceptos de factura; y, si procede, características de la vivienda y clima. Buscaríamos un piloto con un banco y facturas aportadas voluntariamente; ninguno está confirmado. Son fuentes candidatas UCI consumo doméstico, AEMET y ESIOS, con revisión de compatibilidad y condiciones de uso. Limitaremos los datos bancarios al servicio autorizado. Una conexión simulada se identificará como tal.
### Primera versión o MVP
Un módulo de prueba para un suministro: detección de cambios, carga y revisión de facturas, comparación de periodos y explicación comprensible. Mostraremos cómo revisar un aviso y registrar una medida. Primero validaremos una muestra; después construiremos reglas y comparaciones, y probaremos su utilidad. Quedarán fuera la integración bancaria productiva, la contratación de reformas, el control de dispositivos y la financiación real.
### Viabilidad y dudas
La dificultad principal es obtener colaboración del banco, datos y permiso para integrar el servicio. Debemos comprobar si los avisos aportan utilidad frente a las alternativas existentes y cuántas falsas alarmas generan. La predicción de consumo dependerá de series reales suficientes; una fuente pública de otro país no representa por sí sola a los clientes españoles. El ahorro deberá medirse, no prometerse.
## Idea 4
### NexoWatt como aplicación externa
NexoWatt sería una aplicación independiente conectada a las cuentas bancarias que autorice el usuario, para reconocer recibos energéticos, detectar cambios y analizar facturas. Comparte el origen en la publicación de Nerea en LinkedIn y ofrece seguimiento sin depender de la aplicación de un banco concreto.
### Problema y usuario
El usuario es una persona que quiere controlar sus gastos de energía, incluso cuando utiliza varias cuentas. Actualmente consulta movimientos y facturas por separado o utiliza comparadores puntuales. La aplicación reuniría esos datos y facilitaría un seguimiento continuado; debemos validar que el beneficio justifica conectar la cuenta y utilizar otro servicio.
### Uso y valor
La persona conecta una cuenta, confirma los recibos de su vivienda y recibe un aviso cuando un cargo merece revisión. Aporta la factura y obtiene una comparación explicada, con opciones de actuación y seguimiento. Podría valorar cambios de tarifa, hábitos o dispositivos según los datos disponibles; ninguna contratación se ejecutaría automáticamente.
### Datos
Necesitamos identificadores seudónimos de cuentas y suministros, cargos fechados, facturas con días, kWh y precios, y condiciones tarifarias vigentes. Evaluaríamos un agregador bancario, por ejemplo Tink, como candidato sin acuerdo confirmado. Las facturas de voluntarios y UCI consumo doméstico podrían apoyar el estudio; falta obtener y revisar la muestra. El acceso será limitado y autorizado. Si no hay conexión real, utilizaremos un entorno de pruebas o extractos permitidos, diferenciando los datos reales de los simulados.
### Primera versión o MVP
El MVP incluirá conexión de prueba, identificación de recibos, avisos, carga y validación de facturas y comparación de dos periodos. Mostraremos la revisión de un aumento y el registro de una medida. Primero comprobaremos datos y conexión; después construiremos el análisis y probaremos el recorrido. Quedarán fuera la cobertura de todos los bancos, el cambio automático de comercializadora, los préstamos y el control de dispositivos.
### Viabilidad y dudas
Las principales dudas son el coste y la cobertura del agregador, la calidad de los movimientos y la confianza del usuario. Pediremos condiciones de prueba y contrastaremos la utilidad con participantes. Un entorno de pruebas no demuestra conexión a cuentas reales. Ambas variantes de NexoWatt comparten base funcional; el mentor deberá valorar si constituyen ideas suficientemente distintas para la actividad.

## Idea 5
### AQUANT
Aquant es una herramienta de análisis de datos orientada a optimizar la gestión del agua en plantas de la industria papelera (celulosa y papel). 
A partir de datos históricos de producción y consumo, permite analizar las necesidades de agua 
en función de las condiciones de operación, detectar ineficiencias en los procesos de captación, 
tratamiento y reutilización, e identificar oportunidades para reducir el consumo de agua nueva. 
Además, permite cuantificar el impacto económico de las desviaciones detectadas. 
### Problema y usuario 
La fabricación de papel y pulpa requiere grandes cantidades de agua, por lo que su disponibilidad 
y gestión son fundamentales para garantizar la continuidad de la producción y controlar los 
costes industriales. Sin embargo, optimizar su utilización resulta complejo debido a los distintos 
procesos que intervienen y al equilibrio entre el coste de captar agua nueva y el de tratarla para poder reutilizarla. 
AQUANT está dirigida principalmente a responsables de producción e ingenieros de 
procesos. Actualmente, las plantas controlan estos consumos mediante contadores, sistemas de 
monitorización industrial y registros operativos, pero analizar conjuntamente la producción, los 
distintos flujos de agua y los costes asociados requiere un análisis adicional. 
### Uso y valor 
Un responsable de producción quiere evaluar si la gestión del agua de su planta está siendo 
eficiente y si existen oportunidades para reducir su consumo. La herramienta analiza los datos 
de producción y los flujos de agua (captación, consumo, tratamiento y reutilización), identifica 
desviaciones y evalúa posibles alternativas de mejora. Como resultado, proporciona información 
sobre dónde se producen las principales ineficiencias y cuál es su impacto económico, facilitando 
la toma de decisiones sobre la gestión del recurso. 
### Datos 
Serían necesarios datos históricos de producción (toneladas fabricadas y horas de 
funcionamiento), volúmenes de agua captada, consumida, tratada, vertida y reutilizada, 
parámetros de funcionamiento de los tratamientos y costes asociados a la captación, el 
tratamiento y la energía. 
Las principales fuentes candidatas serían los sistemas internos de una planta papelera (SCADA, 
MES, ERP y contadores), así como información pública del sector y datasets industriales abiertos 
como apoyo metodológico. El acceso a los datos internos todavía no está confirmado y 
dependería de la colaboración de una empresa. Su utilización requeriría autorización y podría 
estar sujeta a acuerdos de confidencialidad y anonimización. 
### Primera versión o MVP 
El MVP se desarrollará tomando como caso de estudio una única planta de celulosa concreta, 
todavía por determinar. Se tendrá en cuenta el proceso productivo que utilizan y se analizará su 
gestión del agua a partir de los datos disponibles. 
La primera versión incluirá el análisis de los flujos de agua, la estimación del consumo esperado 
según las condiciones de producción, la detección de desviaciones y la cuantificación de su 
impacto económico. Quedarían fuera de esta primera versión la monitorización en tiempo real, 
el control automático de los tratamientos y su aplicación a otras instalaciones. 
### Viabilidad y dudas 
La principal incertidumbre es conseguir datos suficientemente detallados de una misma planta 
que permitan relacionar la producción con los distintos flujos de agua. Será necesario comprobar 
su disponibilidad, calidad y continuidad para desarrollar un modelo fiable y evaluar si las 
desviaciones detectadas aportan información útil para mejorar la eficiencia del proceso.

## Idea 6
### PALETTE
Tu cesta es tu paleta. Tú decides qué pintar.
La idea: comer mejor no debería significar elegir menos
   
Queremos cuidarnos, sentirnos bien, ganar músculo, perder grasa o simplemente alimentarnos mejor. Pero, con frecuencia, el camino que encontramos pasa por menús cerrados, cantidades exactas y aplicaciones que nos dicen cuánto nos queda por comer.

¿Y si existiera otra forma?

Imagina entrar al supermercado con un objetivo en mente, pero sin una lista de comidas que debas preparar. Poder elegir lo que te apetece, descubrir qué te aporta cada alimento y saber cómo encajan todas esas elecciones entre sí.

Eso es Palette.

Una aplicación que convierte tu cesta de la compra en una paleta de posibilidades. Tú eliges los alimentos; Palette interpreta el conjunto y te ayuda a descubrir cómo puedes acercar tus elecciones a tus objetivos.
Sin menús impuestos. Sin registrar cada bocado. Sin convertir la alimentación en una sucesión de decisiones correctas o incorrectas.

Nosotros ponemos la información. Tú pones la creatividad.

### Problema y usuario
sabemos lo que queremos conseguir, pero no siempre cómo elegir
Pensemos en alguien que quiere ganar masa muscular. Sabe que la proteína importa, pero ¿significa eso que su cesta debe llenarse únicamente de alimentos proteicos? ¿Qué papel desempeñan el resto de los nutrientes? ¿Cómo puede comprar con criterio sin repetir siempre las mismas comidas?

O en una persona que quiere mejorar sus hábitos alimentarios, pero disfruta improvisando en la cocina. No necesita que le organicen los próximos siete días. Necesita comprender mejor las opciones que tiene delante.

La información nutricional existe, pero suele llegar fragmentada: etiquetas, recomendaciones generales, puntuaciones de productos o aplicaciones de seguimiento.

El reto no es conocer cada alimento por separado. Es entender qué estamos construyendo al combinarlos.

Palette está pensado inicialmente para adultos que hacen su propia compra, tienen objetivos alimentarios generales y buscan orientación sin renunciar a su autonomía.

No pretende sustituir las herramientas nutricionales existentes. Queremos investigar si existe espacio para una experiencia distinta: una que acompañe la elección, en lugar de organizar toda la alimentación alrededor de un plan.

Una persona. Un objetivo. Cientos de combinaciones posibles.

Imaginemos que Lucía entrena fuerza y quiere favorecer su ganancia muscular. Le gusta cocinar, probar alimentos nuevos y decidir sobre la marcha qué preparar.

En el supermercado empieza a llenar su cesta. Añade huevos, yogur, arroz, tomates, garbanzos y otros productos que le apetecen. Los incorpora a Palette escaneándolos o buscándolos en la aplicación.
Con cada producto, su paleta cambia.

No aparece un menú obligatorio ni una lista de prohibiciones. En su lugar, descubre qué grupos de alimentos ha incorporado, qué aportaciones nutricionales puede estimar la aplicación y qué opciones podrían complementar su selección.

Quizá Palette le sugiera explorar otras fuentes de fibra. Quizá le muestre cómo un alimento que no había considerado puede ampliar sus posibilidades para cocinar. O quizá su cesta ya sea suficientemente variada según los indicadores disponibles y no necesite ninguna sugerencia adicional.

Lucía no sale del supermercado con una dieta. Sale con sus elecciones y con más información para aprovecharlas.

La experiencia se completa con pequeñas misiones, descubrimientos y explicaciones que invitan a aprender sin juzgar.

Aquí está nuestra propuesta de valor: convertir una tarea cotidiana en un momento de aprendizaje, autonomía y cuidado personal.

Y detrás hay una pregunta que nos interesa especialmente: ¿puede una experiencia de compra más informada y flexible hacer que las personas se sientan más seguras y satisfechas con sus decisiones alimentarias?
### Datos
entender lo que elegimos, no vigilar lo que comemos.

Su punto de partida es la cesta.

Asumimos, como hipótesis de funcionamiento, que la mayor parte de los alimentos comprados están destinados al consumo. Por eso nos interesa analizar las decisiones de compra, no monitorizar lo que ocurre después.

Para hacerlo, necesitamos combinar tres tipos de información.

Los alimentos. Qué productos son, a qué categorías pertenecen, cuáles son sus ingredientes y qué composición nutricional tienen. Como fuentes candidatas contamos con Open Food Facts (https://world.openfoodfacts.org/) para productos comerciales y BEDCA (https://www.bedca.net/) para composición alimentaria. Debemos comprobar su cobertura, calidad y condiciones de reutilización.

La cesta. Qué alimentos se han seleccionado, en qué cantidades aproximadas y, cuando sea útil, para cuántas personas o qué periodo se realiza la compra.

La persona. Qué objetivo general persigue y qué preferencias o restricciones decide compartir. Los criterios para interpretar esa información se apoyarían en recomendaciones nutricionales fundamentadas, como las de AESAN y OMS.

Con estos datos podemos estudiar la diversidad de la compra, estimar sus aportaciones nutricionales y proponer formas de complementarla.

Hay un límite que queremos dejar claro: comprar determinados alimentos no garantiza consumirlos en una cantidad concreta ni alcanzar un resultado físico específico.

Palette no promete eso. Su utilidad está en ayudar a elegir mejor con la información disponible, respetando la privacidad y evitando recoger datos innecesarios.

### Primera versión o MVP
No necesitamos empezar con todos los supermercados, todos los alimentos ni todos los objetivos posibles.
Queremos construir una primera experiencia que responda a una pregunta sencilla:
¿Podemos transformar una cesta de productos en orientación nutricional que resulte útil para quien está comprando?

Nuestro MVP permitiría elegir un objetivo alimentario general, construir una cesta virtual con productos de un catálogo reducido y visualizar cómo cambia su composición al añadir o retirar alimentos.

El usuario recibiría indicadores comprensibles, sugerencias contextualizadas y pequeñas explicaciones educativas.

La demostración sería muy visual: dos personas con un mismo objetivo podrían construir cestas diferentes y descubrir distintas posibilidades para complementarlas.

En esta primera versión no incluiríamos dietas clínicas, seguimiento del consumo, registro del desperdicio ni predicciones de resultados corporales.

Queremos demostrar que la libertad de elección y la orientación nutricional pueden convivir en un mismo producto.
### Viabilidad y dudas 
Que la idea sea tan útil como atractiva
La metáfora es sencilla. Convertirla en un producto fiable es el verdadero desafío.

Primero tendremos que comprobar si las bases de datos contienen suficiente información de los productos que las personas compran habitualmente.

Después, necesitaremos definir indicadores nutricionales que permitan interpretar una cesta sin confundir lo comprado con lo consumido. No se trata de crear una puntuación arbitraria, sino de ofrecer información explicable y respaldada por criterios nutricionales.

También tendremos que descubrir si registrar productos resulta cómodo y si nuestras sugerencias aportan algo que las aplicaciones actuales no ofrecen de la misma manera.

Por último, queremos comprobar si la experiencia despierta curiosidad, confianza y satisfacción. Para ello, podremos probar el prototipo con usuarios y recoger sus impresiones antes y después de utilizarlo.

No damos por hecho que Palette cambiará los hábitos alimentarios. Queremos investigar si ofrecer conocimiento sin imponer decisiones puede ser una forma útil de acompañar el cambio.

### Una ultima idea
Hay muchas maneras de alimentarse bien. Y también muchas maneras de disfrutar de la comida.
No queremos que todas las personas terminen con la misma cesta, las mismas recetas o el mismo menú.
Queremos que cada una tenga más herramientas para construir algo que encaje con sus objetivos, sus preferencias y su manera de vivir.
Porque cuidar tu alimentación no debería quitarte la libertad de elegir. Debería darte más razones para hacerlo.

## Idea 7
### Vitalia acompañamiento y salidas seguras
Herramienta que combina localización, alertas y una ficha personal accesible mediante QR para apoyar a residentes con riesgo de salidas inseguras. Su propósito es aliviar la angustia, prevenir daños y ayudar al personal a acompañar con calma, respeto y conocimiento de cada persona.
### Problema y usuario
En Vitalia hay residentes que, en momentos de desorientación o malestar, intentan salir sin el apoyo que necesitan. El personal mantiene supervisión y atiende estas situaciones, pero conocer las preferencias y la historia de todos resulta difícil. Los usuarios serían profesionales asistenciales; los beneficiarios, los residentes y sus familias.
### Uso y valor
Una profesional recibe un aviso de proximidad a una salida y comprueba la situación. Consulta la ficha para conocer cómo dirigirse al residente, qué le tranquiliza y qué temas conviene evitar; ofrece una actividad o recuerdo aprobado y registra la respuesta. La finalidad es atender antes y reducir el sufrimiento, respetando la movilidad y las salidas previstas en el plan individual.
### Datos
Necesitamos valoraciones de supervisión, incidencias e intentos de salida fechados, acompañamientos, preferencias, desencadenantes observados y resultados de las intervenciones. Para localizar: asignación de pulsera, lecturas por zona, fecha, calidad de señal, batería y mapa del centro. Según lo trasladado, Vitalia facilitaría datos disponibles de residentes actuales y apoyo de todo el personal sanitario. Faltan confirmar históricos, préstamo e integración de pulseras. El QR abrirá una ficha protegida; datos clínicos, fotos y contactos tendrán acceso restringido. Simularemos trayectorias si faltan dispositivos, identificándolas como ficticias.
### Primera versión o MVP
El MVP incluirá ficha personal con QR, recursos reales aprobados, registro de acompañamientos y alertas sencillas por zonas, con sensores compatibles o un simulador. La IA ayudará al profesional a consultar la ficha. Primero revisaremos datos y pautas; después probaremos el recorrido y las alertas con el equipo. Quedarán fuera restricciones automáticas, predicciones no validadas y llamadas que suplanten a familiares fallecidos; estas últimas requerirían investigación específica (dado que está comprobado que a los pacientes de estas patologías les calma que se les siga la corriente, no negarles su realidad. Si dicen que quieren hablar con su padre, lo bueno es "dejarles hablar" con él o , al menos, saber todos los detalles de su padre para pooder decir al paciente que su padre ha llamado y ha dado el mensaje que espere)
### Viabilidad y dudas
La dificultad principal es disponer de localización fiable y episodios bien registrados; el movimiento no demuestra intención de salir. Mediremos cobertura, falsas alarmas, tiempo de respuesta y bienestar observado. Una ficha actual no basta para entrenar un predictor: hacen falta seguimiento y eventos suficientes. Las actividades se individualizarán y revisarán si generan malestar; el prototipo apoyará la atención profesional.

## Idea 8
### Gestión residencial inteligente para Vitalia
Sistema de mejora de la gestión residencial que aprovecha el aplicativo existente para automatizar seguimiento, coordinar profesionales y personalizar la atención. La propuesta integra alertas de cuidados, informes para familias y una evolución hacia la verificación de medicación, con el bienestar del residente como finalidad.
### Problema y usuario
Según lo trasladado por dirección, el sistema del centro registra y programa tareas, pero no genera avisos ni dispone de plazos para activar alertas. El seguimiento exige comprobación manual. Las evaluaciones de enfermería, fisioterapia, terapia ocupacional y psicología se elaboran por separado, dificultando su consolidación. Los usuarios serían profesionales asistenciales, dirección y administración; residentes y familias se beneficiarían de mayor continuidad y coordinación.
### Uso y valor
Una cura programada llega al momento de revisión sin registro de realización o justificación. El profesional recibe un aviso y, si sigue pendiente, este escala al responsable definido. La ficha permite consultar evolución, observaciones y fotografías cuando proceda; la ausencia de registro se distingue de una actuación no realizada. Al cierre mensual o trimestral, el sistema reúne evaluaciones, señala aportaciones pendientes y prepara un informe para familias con cambios documentados y comparables. Los profesionales lo validan antes de enviarlo.
### Datos
Necesitamos tareas, programación, responsables, estados, fechas reales y motivos de aplazamiento; registros de cuidados, lesiones y fotografías pertinentes; evaluaciones por área e informes previos. Para la futura verificación de medicación: pauta vigente, identificadores de residente y dosis, registros de administración e incidencias. Según la colaboración comunicada, contaríamos con información del grupo Vitalia y apoyo de dirección, personal asistencial y departamento informático. Falta concretar formatos, histórico e integración. El estudio utilizará datos mínimos seudonimizados y acceso restringido; las simulaciones se identificarán y no probarán eficacia asistencial.
### Primera versión o MVP
Un piloto en un centro con tres funciones: alertas configurables para un tipo de cuidado, panel de pendientes y borrador de informe que reúna dos áreas. El equipo definirá plazos, destinatarios y escalado según los planes individuales. La IA resumirá registros con trazabilidad y revisión humana. Primero revisaremos datos y procesos; después construiremos y probaremos el flujo. Quedarán para una ampliación el análisis clínico de fotografías y el cajetín de medicación vinculado a pulsera. Abrirlo no equivaldría a registrar una administración.
### Viabilidad y dudas
La principal dificultad es integrar datos fiables y actualizados sin duplicar trabajo. Con informática comprobaremos exportaciones o interfaces, y con el personal validaremos reglas, carga de avisos y personalización. Mediremos pendientes detectados, tiempo de respuesta, falsas alertas y tiempo de preparación de informes. El prototipo será una mejora acotada del sistema de gestión. La medicación requerirá comprobar pulseras, hardware, identificación y procedimientos ante fallos; ninguna predicción o recomendación clínica se utilizará sin validación.
## Idea 9
### Vitalia nutrición personalizada
Sistema de apoyo para detectar señales de riesgo nutricional y adaptar las raciones del menú de Vitalia, con foco inicial en Vitalia Jardín de Tardajos. Reunirá la evolución de cada residente, alertas revisables y propuestas de cantidades validadas por el equipo sanitario; la predicción de desnutrición se estudiará si los datos lo permiten.
### Problema y usuario
La dirección identifica preocupación por la desnutrición, especialmente en residentes con dependencia elevada, encamamiento o deterioro cognitivo. Actualmente se registra el peso y, en algunos casos, la ingesta, y el equipo trabaja con menús semanales repetidos. Enfermería y los profesionales responsables de nutrición necesitan relacionar evolución, consumo y situación clínica para individualizar la atención.
### Uso y valor
Una profesional detecta una pérdida de peso o una reducción de ingesta en el panel, comprueba los datos y registra su valoración. Para el menú del día, consulta una propuesta de raciones ajustada a objetivos y restricciones aprobados. Cocina recibe el plan validado y el personal registra lo consumido. El valor buscado es revisar antes y ofrecer una alimentación adecuada a cada persona.
### Datos
Necesitamos pesos fechados, talla o método alternativo, ingesta y forma de registro, valoraciones nutricionales, autonomía, deglución, restricciones y datos clínicos pertinentes. De cocina: menús, ingredientes, cantidades, rendimiento y nutrientes por ración. Según lo comunicado, Vitalia facilitaría datos de residentes actuales y apoyo de todo el personal sanitario; registra pesos y parte de la ingesta y ofrece menús y analíticas. Faltan confirmar extracción, periodos y calidad. Usaremos códigos de estudio y acceso restringido. Los datos sintéticos cubrirán pruebas, sin demostrar capacidad predictiva clínica.
### Primera versión o MVP
El MVP mostrará evolución de peso e ingesta, alertas por reglas acordadas y cálculo de raciones para un pequeño catálogo real de recetas. Dos tareas: revisar una alerta y aprobar una propuesta de menú. Empezaremos auditando una muestra y las recetas, construiremos los cálculos y los validaremos con profesionales. Quedarán fuera el diagnóstico automático, la prescripción autónoma y un modelo predictivo sin validación.
### Viabilidad y dudas
La dificultad principal es disponer de seguimiento suficiente y episodios de desnutrición confirmados para evaluar modelos. Comprobaremos cobertura de ingesta, calidad de pesos y recetas cuantificadas. Sin etiquetas adecuadas mantendremos seguimiento y reglas, revisando el alcance académico con el profesor. El equipo sanitario validará objetivos y resultados, incluidos cuidados de final de vida cuando corresponda.
## Idea 10
### Gestión de nutrición (NutriSmart)
Sistema que facilite la elección de comidas en función de los datos del usuario y datos 
precisos de alimentación. No se busca una alimentación estricta. La aplicación ofrece 
recomendaciones saludables personalizadas sin requerir conocimientos nutricionales 
avanzados. 
### Problema y usuario 
Actualmente hay muchas personas que buscan tener una alimentación más nutricional 
pero no saben muy bien cómo seguirla o bien desconocen qué tipo de alimentos pueden 
tomar o cuando es correcto ingerirlos y tienden a pensar que una buena alimentación 
es tener exclusivamente una dieta estricta. 

Al final las personas mas casuales suelen tener que acabar buscando su propia 
información en diferentes sitios web que ellos encuentren o preguntando a la IA la cual 
puede dar diferentes respuestas en función de como cada persona realiza la pregunta, 
esto lleva a que cada persona se haga ideas diferentes de como comer que quizás no 
son del todo acertadas para su situación. 
### Uso y valor
Un usuario ha registrado previamente sus datos físicos generales, ahora, el usuario 
diariamente puede mencionar que ha desayunado, comido o cenado, así como si ha 
realizado algún tipo de ejercicio o actividad física, procede a solicitar recomendaciones 
de próximas comidas en función de lo que previamente haya mencionado. La aplicación 
usando los datos recibidos, así como diferentes datos comunes sobre nutrición y platos 
comunes que suelen hacerse en el ámbito nutricional, le aconsejará y dará 
recomendación sobre que puede comer a continuación.  

Si se especifica lo que se ha desayunado y si se realiza alguna actividad, la herramienta 
ha de ser capaz de recomendar que sería buena idea tomarse para comer y ayudar a 
tener presente cual podría ser la cena en función de lo que tenga pensado hacer el 
usuario tras la comida. La aplicación aprende sobre los hábitos del usuario y ha de ser 
capaz de predecir costumbres alimenticias del usuario e ir ajustando sus 
recomendaciones para que el usuario encuentre comidas saludables dentro del espectro 
de comidas que le gustan. 
### Datos
Sería necesario contar con un registro de datos de nutrición con comidas y alimentos y 
sus valores nutricionales.

Open Food Facts: Contiene una gran cantidad de productos alimenticios con sus 
propiedades nutricionales. Permite abiertamente el uso de sus datos en otros 
proyectos (acreditando y siempre manteniendo los datos públicos):  
https://world.openfoodfacts.org/ 

BEDCA: Base Española de Datos de Composición de Alimentos: Se puede utilizar 
siempre y cuando se acredite y no sea uso comercial (En tal caso se debe recibir su 
autorización) https://www.bedca.net/ 

TheMealDB API: API gratuita sobre recetas tiene versión free y versión Premium 
(10€ one time for life) https://www.themealdb.com/ 

### MVP
La primera versión de la herramienta debería permitir guardar datos básicos, peso 
altura, etc y mediante un chat simple, el usuario explicará que ha desayunado o comido 
y que la aplicación pueda recomendarle de manera clara que puede comer/cenar, dando 
comidas precisas que tengan sentido. La aplicación ha de poder ir guardando las comidas 
del usuario y ser capaz de predicciones de comida para días más allá del actual.  

La herramienta a partir de ahí permite ser expandible en muchos ámbitos. 
### Viabilidad 
Se desconoce si los datos disponibles serán suficientes para poder hacer un sistema que 
de realmente recomendaciones acertadas o si una herramienta precisa como se ha 
descrito quizás requiera mucho más trabajo del que prevemos.



