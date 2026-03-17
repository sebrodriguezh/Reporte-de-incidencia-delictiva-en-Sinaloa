import pprint

from dash import html

from processing.loader import get_aseguramientos_df, get_operativos_df, get_personas_df
from processing.mapping import MAPEO_CANTIDAD_PRESENTE, MAPEO_HOMOLOGACION_FUENTE
from processing.stats import build_overview_text, count_records, get_rango_fechas, get_today
codigo_homologacion = pprint.pformat(MAPEO_HOMOLOGACION_FUENTE, width=80)
codigo_homologacion_cantidad_presente = pprint.pformat(MAPEO_CANTIDAD_PRESENTE)

def layout_home():
    df_detenciones = get_operativos_df()
    df_personas = get_personas_df()
    df_aseguramientos = get_aseguramientos_df()

    fecha_actual = get_today()
    primera_det, ultima_det = get_rango_fechas(df_detenciones)
    num_detenciones = count_records(df_detenciones)
    personas_det = count_records(df_personas)
    num_aseguramientos = count_records(df_aseguramientos)
    resumen = build_overview_text(fecha_actual, num_detenciones, primera_det, ultima_det, personas_det, num_aseguramientos)

    return html.Div([
        html.H1("I. Panorama General", className="section-title"),

        html.P("""
            A poco más de un año de haber iniciado la actual administración, el Gabinete de Seguridad ha venido presentando de manera regular las acciones emprendidas en materia de seguridad pública. En estos informes, y a manera de ejercicio de rendición de cuentas, se comparten cifras que abarcan desde avances en programas como el de desarme voluntario hasta indicadores sobre homicidios, detenciones y el despliegue de fuerzas armadas en distintas regiones del país.
            """,
            className="section-paragraph"),
        html.P("""
            Dentro de estas presentaciones, destaca un segmento específico, a cargo del Secretario de Seguridad y Protección Ciudadana, Omar García Harfuch, 
            en el que dedica un espacio a exponer los llamados "resultados clave" de la Estrategia Nacional de Seguridad, que
            comúnmente contiene un recuento de operativos realizados semanas antes de la presentación de los informes mensuales.
            """,
            className="section-paragraph"),
        html.P("""
            La información que se comparte en este segmento es amplia y heterogénea, y responde en buena medida
            a su propia naturaleza. Si bien las acciones presentadas se comparten como "resultados relevantes", 
            los criterios empleados para determinar qué actividades son incluidas dentro de esta categoría no son
            explícitos. Asimismo, el énfasis suele estar menos en el operativo en sí y más en lo que resultó de este.
            Así, dependiendo de la conferencia matutina, el Secretario de Seguridad puede hacer referencia a órdenes de aprehensión,
            detenciones, aseguramientos o desmantelamientos de organizaciones criminales, ya sea de manera aislada o como parte de
            operativos que derivaron en una combinación de estos.
            """,
            className='section-paragraph'),
        html.P("""
            No obstante, la presentación constante de estos datos permite aproximarse a la mirada desde la cual
            el Gabinete de Seguridad, y en particular el Secretario Omar García Harfuch, observa las prioridades en
            materia de seguridad pública. Al concentar y organizar esta información, se vuelve posible identificar, por lo menos mes con mes,
            qué acciones se están priorizando, en qué terrirorios se concentran, qué instituciones participan y qué 
            es lo que se considera relevante en el marco de la Estrategia Nacional de Seguridad.
            """,
            className="section-paragraph"),
        
        html.P("""
            Con base en esto, se llevó a cabo un ejercicio de recopilación y organización de las cifras presentadas en
            los informes mensuales de seguridad que. Dada la variabilidad de la información, estas se desagregaron en tres 
            bases de datos distintas, todas ellas vinculadas a un identificador único de operativo. 
            """,
            className="section-paragraph"),
        html.P("""
            Esta decisión responde al hecho de que un mismo operativo anunciado puede derivar en la detención de personas,
            en aseguramientos de distinto tipo, o en una combinación de ambos. Asimismo, en diversas ocasiones se reportaron
            operativos conjuntos que abarcan más de una entidad o municipio. Dado que no siempre es posible determinar qué resultado
            correspondió a qué persona o a qué ubicación, se optó por un conteo independiente de cada uno de estos elementos. 
            """,
            className='section-paragraph'),
        
        html.Ul([
            html.Li([
                html.Code("OPERATIVOS", className="inline-code"),
                ": Registra la información general de cada operativo anunciado, incluyendo la fecha, la ciudad y entidad en las que se reporta, el monto asegurado, las agencias participantes y la conferencia matutina en la que se dio a conocer."
            ]),
            html.Li([
                html.Code("PERSONAS", className="inline-code"),
                ": Registra a las personas detenidas tras el operativo. Dado que en muchos casos la información se presenta de manera agregada (por ejemplo, “10 personas detenidas”), cada persona fue contabilizada de manera individual para asegurar un conteo consistente, aun cuando no siempre se dispone de datos como nombre, edad o cargo."
            ]),
            html.Li([
                html.Code("ASEGURAMIENTOS", className="inline-code"),
                ": Registra los bienes, armas y sustancias aseguradas como resultado de los operativos, organizados por tipo de artículo y, cuando se reporta, por unidad de medida."
            ]),
        ], className="section-list"),

        resumen,

        html.H1("II. Procesamiento de datos", className="section-title"),

        html.P(
            """
            Los datos dentro de las bases originales son registrados tal como son presentados en las
            conferencias matutinas, ya sea a partir de las diapositivas proyectadas o del discurso del Secretario de Seguridad y Protección Ciudadana, según sea el caso.
            Este ejercicio de transcripción fiel permitió conservar la información original, pero generó también una 
            variación significativa entre los valores registrados, particularmente en campos como el de las instituciones participantes y
            los aseguramientos reportados. Como consecuencia, se observaron numersoso valores únicos que dificultan el conteo
            y la identificación de patrones.
            """,
            className='section-paragraph'
        ),

        html.P(
            """
            Para atender esta problemática, se llevó a cabo un proceso de homologación detallado a continuación. 
            Con respecto a los municipios, estos fueron registrados originalmente tal como se mencionaron en las conferencias; 
            en diversas ocasiones, las referencias que se hicieron no correspondían a municipios formales, sino a zonas específicas, localidades o cabeceras municipales. 
            Con el objetivo de facilitar la representación espacial de estos datos, los nombres se homologaron de acuerdo con las Clave Geoestadística (CVE) del INEGI.  
            Aunque este proceso implicó necesariamente una pérdida de granularidad, se logra reducir así la variabilidad en las celdas. 
            Un criterio similar se aplicó para las entidades federativas, cuyos nombres fueron homologados a su denominación oficial completa.
            """,
            className='section-paragraph'
        ),
        html.P("""
            En el caso de las instituciones participantes, se decidió agruparlas por nivel institucional. Esta decisión responde a que,
            de haberse conservado la denominación específica de cada dependencia estatal o local, la dispersión de valores habría impedido 
            también una lectura agregada. De este modo, las corporaciones se homologaron en categorías más amplias, como fuerzas federales 
            o policías estatales, preservando la capacidad de análisis y enfatizando el tipo de agencia involucrada.
            """, className='section-paragraph'),
        html.P("""
            A continuación se muestra el código empleado para esta homologación:
            """, className='section-paragraph'),
        html.Pre(
            html.Code(codigo_homologacion, className='code-block')
        ),
        html.P("""
            Sobre la base de datos de personas detenidas, esta presenta, a primera vista, un número considerable de 
            celdas vacías. Esto obedece a la forma en que la información fue presentada originalmente: en la mayoría de los casos,
            las cifras se reportaron de manera agregada-por ejemplo, “10 personas detenidas” o “20 personas detenidas”-sin mayor detalle.
            Cuando fue posible, esta información se complementó mediante la consulta de otras fuentes públicas, como las fichas que publica el Gabinete de Seguridad,
            publicaciones en redes sociales del propio Secretario de Seguridad o notas de medios nacionales y locales. 
            Aun así, una proporción importante de los registros permanece sin información detallada. No obstante, se consideró metodológicamente importante
            asignarle un registro individual a cada persona mencionada con el fin de asegurar su conteo dentro del universo total de detenciones.
            """
            , className='section-paragraph'),
        html.P("""
            Asimismo, en los casos en que se reportó la detención de líderes u objetivos prioritarios, se asumió que las personas detenidas
            junto con ellos durante el mismo operativo formaban parte de la misma organización.
            """, className="section-paragraph"),
        html.P("""
            La base de aseguramientos también presentó retos particulares. En algunos casos, durante la conferencia se 
            especificó tanto el tipo de bien como la cantidad asegurada; en otros, únicamente se mencionó el aseguramiento 
            sin detallar unidades.
            Dado que se priorizó evitar supuestos que pudieran distorsionar el conteo, la homologación de este conjunto de datos es más conservadora. 
            Por ejemplo, cuando se reportó el aseguramiento de vehículos sin especificar una cantidad, no se homologó al singular, ya que al menos se
            tiene certeza de que se trataba de más de una unidad.*
            """, className="section-paragraph"),
        html.P("""
            A continuación se muestra el código empleado para esta homologación:
            """, className='section-paragraph'),
        html.Pre(
            html.Code(codigo_homologacion_cantidad_presente, className='code-block')
        ),

    ], className="section-container content-container")
