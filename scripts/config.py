"""Listas y ajustes del tablero. Se edita aquí; build.py no hace falta tocarlo."""

# Etiquetas de Polymarket de donde sale el universo. Las que no existan se ignoran.
ETIQUETAS = ['geopolitics', 'world', 'economy', 'middle-east', 'ukraine', 'china',
             'africa', 'mexico', 'latin-america', 'ai', 'climate', 'health']
# Un evento con cualquiera de estas etiquetas se descarta.
ETIQUETAS_VETADAS = {'sports', 'esports', 'crypto', 'pop-culture', 'culture', 'entertainment',
                     'movies', 'music', 'gaming', 'celebrities', 'weather', 'mentions', 'awards',
                     'nba', 'nfl', 'nhl', 'mlb', 'soccer', 'tennis', 'ufc', 'golf'}

MIN_VOLUMEN = 10000            # dólares apostados mínimos por línea
MAX_LINEAS_POR_EVENTO = 6
MAX_EVENTOS_POR_SECTOR = 14   # de guerra y catástrofe
MAX_PODER_POR_SECTOR = 6      # de quién manda
MAX_PAGINAS = 4                # páginas de 100 eventos por etiqueta
MIN_EVENTOS_PARA_PUBLICAR = 8  # con menos, se conserva el último dato bueno

# ---------- De qué trata cada mercado ----------
# Cada mercado cae en uno de tres tipos, según su título y sus preguntas (en inglés):
#   catastrofe  guerra, armas, golpes, hambrunas, pandemias, crisis: lo que promete el encabezado
#   poder       quién gobierna: salidas de líderes, elecciones nacionales
#   ruido       todo lo demás (bancos centrales, precios de chips, política local): no se publica
# Se revisa en este orden: catástrofe, ruido, poder. Lo que no cae en ninguna lista es ruido.
CLAVES_CATASTROFE = [
    'war', 'wars', 'world war', 'civil war', 'invade', 'invades', 'invaded', 'invasion',
    'strike', 'strikes', 'airstrike', 'airstrikes', 'attack', 'attacks', 'bomb', 'bombs',
    'bombing', 'military', 'clash', 'clashes', 'troops', 'ceasefire', 'truce', 'peace deal',
    'peace agreement', 'diplomatic meeting', 'nuclear', 'nuke', 'nukes', 'missile', 'missiles',
    'icbm', 'warhead', 'capture', 'captures', 'captured', 'enter', 'enters', 'blockade',
    'blockades', 'annex', 'annexes', 'no longer under', 'strait', 'canal', 'coup', 'regime',
    'martial law', 'genocide', 'famine', 'pandemic', 'epidemic', 'outbreak', 'bird flu', 'h5n1',
    'earthquake', 'hurricane', 'tsunami', 'volcano', 'recession', 'depression', 'default',
    'defaults', 'financial crisis', 'crude oil', 'hostage', 'hostages', 'assassinated',
    'assassination', 'terrorist', 'expel', 'embargo', 'sanctions', 'drone', 'drones', 'nato',
    'doomsday', 'extinction',
]
CLAVES_RUIDO = [
    'governor', 'mayor', 'mayoral', 'congress election', 'senate', 'house of representatives',
    'primary', 'local elections', 'odds leader', 'runner-up', 'ceo', 'ceos', 'standing committee', 'decision in', 'rate cut',
    'rate cuts', 'interest rate', 'interest rates', 'fed decision', 'fed decisions', 'inflation',
    'gdp', 'mortgage', 'national debt', 'taxes', 'rental price', 'valuation', 'ipo', 'market cap',
    'ai model', 'best ai', 'millennium', 'revenue', 'acquired', 'rename', 'bank of',
    'reserve bank', 'central bank', 'national bank', 'ecb',
]
CLAVES_PODER = [
    'out as', 'out by', 'out before', 'out of power', 'out in', 'resign', 'resigns',
    'resignation', 'impeach', 'impeached', 'impeachment', 'removed from office', 'election',
    'elections', 'presidential', 'president', 'prime minister', 'supreme leader',
    'general secretary', 'chancellor', 'leader', 'government formed', 'coalition', 'referendum',
    'successor', 'custody', 'arrested', 'prison', 'exile', 'return to', 'extradited',
]
# Frases que se borran antes de clasificar, porque suenan a catástrofe y no lo son.
IGNORAR_TIPO = ['enter the race', 'enters the race', 'enter the primary', 'price war',
                'star wars', 'culture war', 'war of words', 'nuclear option', 'nuclear family',
                'strike down', 'strikes down', 'military companies', 'crude oil production']

# Tus listas (slugs de polymarket.com/event/<slug>)
FIJADOS = []        # siempre visibles
VETADOS = []        # nunca visibles
REUBICADOS = {}     # {'slug': 'id-de-sector'}

SECTORES = [
    ('nuclear', 'Armas nucleares y riesgos existenciales'),
    ('asia-occidental', 'Asia Occidental'),
    ('europa', 'Rusia, Ucrania y Europa'),
    ('asia-oriental', 'Asia Oriental'),
    ('asia-sur', 'Asia del Sur'),
    ('africa', 'África'),
    ('america-latina', 'México, América Latina y el Caribe'),
    ('eeuu', 'Estados Unidos: guerra, aranceles y poder'),
    ('economia', 'Energía, comida y economía'),
    ('ia', 'IA y riesgo tecnológico'),
    ('pandemias', 'Pandemias, clima y desastres'),
    ('otros', 'Otros temas'),
]

# Temas que mandan sobre el país.
TEMAS_ALTOS = [
    ('nuclear', ['nuclear', 'nuke', 'nukes', 'atomic', 'world war', 'ww3', 'wwiii',
                 'doomsday', 'icbm', 'warhead', 'warheads']),
]
# Temas que aplican si no hay un país (distinto de EE.UU.) en el texto.
TEMAS = [
    ('europa', ['nato']),
    ('ia', ['ai', 'agi', 'artificial intelligence', 'superintelligence', 'openai', 'anthropic']),
    ('pandemias', ['pandemic', 'bird flu', 'h5n1', 'outbreak', 'virus', 'measles', 'hurricane',
                   'earthquake', 'climate', 'hottest year', 'famine', 'wildfire', 'wildfires',
                   'volcano', 'tsunami', 'flood', 'floods']),
    ('economia', ['fed', 'federal reserve', 'interest rate', 'interest rates', 'rate cut',
                  'recession', 'inflation', 'cpi', 'oil', 'crude', 'brent', 'wti', 'opec',
                  'tariff', 'tariffs', 'gdp', 'gold', 'wheat', 'food prices', 'debt ceiling',
                  'unemployment', 'default', 'defaults', 'debt']),
]

# Frases que se borran antes de buscar países.
IGNORAR = ['new mexico', 'latin american', 'south american', 'north american',
           'american samoa', 'papua new guinea']


def P(num, es, iso3, sector, claves, sub=''):
    return num, dict(es=es, iso3=iso3, sector=sector, sub=sub, claves=claves.split('|'))


# Código ISO numérico (el que usa el mapa), nombre, ISO3, sector, palabras clave en inglés.
PAISES = dict([
    P('364', 'Irán', 'IRN', 'asia-occidental', 'iran|iranian|iranians|tehran|khamenei|irgc|hormuz'),
    P('376', 'Israel', 'ISR', 'asia-occidental', 'israel|israeli|israelis|netanyahu|idf|knesset'),
    P('275', 'Palestina', 'PSE', 'asia-occidental', 'palestine|palestinian|palestinians|gaza|west bank|hamas|rafah'),
    P('422', 'Líbano', 'LBN', 'asia-occidental', 'lebanon|lebanese|hezbollah|beirut'),
    P('760', 'Siria', 'SYR', 'asia-occidental', 'syria|syrian|damascus'),
    P('887', 'Yemen', 'YEM', 'asia-occidental', 'yemen|yemeni|houthi|houthis|bab el-mandeb|red sea|aden'),
    P('368', 'Irak', 'IRQ', 'asia-occidental', 'iraq|iraqi|baghdad'),
    P('682', 'Arabia Saudita', 'SAU', 'asia-occidental', 'saudi arabia|saudi|riyadh'),
    P('634', 'Catar', 'QAT', 'asia-occidental', 'qatar|qatari|doha'),
    P('784', 'Emiratos Árabes Unidos', 'ARE', 'asia-occidental', 'uae|united arab emirates|emirati|dubai|abu dhabi'),
    P('792', 'Turquía', 'TUR', 'asia-occidental', 'turkey|türkiye|turkiye|turkish|erdogan'),
    P('400', 'Jordania', 'JOR', 'asia-occidental', 'jordanian|amman'),
    P('414', 'Kuwait', 'KWT', 'asia-occidental', 'kuwait|kuwaiti'),
    P('512', 'Omán', 'OMN', 'asia-occidental', 'oman|omani'),
    P('051', 'Armenia', 'ARM', 'asia-occidental', 'armenia|armenian'),
    P('031', 'Azerbaiyán', 'AZE', 'asia-occidental', 'azerbaijan|azerbaijani|baku'),
    P('643', 'Rusia', 'RUS', 'europa', 'russia|russian|russians|putin|kremlin|moscow'),
    P('804', 'Ucrania', 'UKR', 'europa', 'ukraine|ukrainian|ukrainians|zelensky|zelenskyy|kyiv|crimea|crimean|donbas'),
    P('112', 'Bielorrusia', 'BLR', 'europa', 'belarus|belarusian|lukashenko'),
    P('616', 'Polonia', 'POL', 'europa', 'poland|polish'),
    P('276', 'Alemania', 'DEU', 'europa', 'germany|german'),
    P('250', 'Francia', 'FRA', 'europa', 'france|french|macron'),
    P('826', 'Reino Unido', 'GBR', 'europa', 'united kingdom|uk|britain|british|starmer'),
    P('348', 'Hungría', 'HUN', 'europa', 'hungary|hungarian|orban'),
    P('498', 'Moldavia', 'MDA', 'europa', 'moldova|moldovan'),
    P('688', 'Serbia', 'SRB', 'europa', 'serbia|serbian'),
    P('233', 'Estonia', 'EST', 'europa', 'estonia|estonian'),
    P('428', 'Letonia', 'LVA', 'europa', 'latvia|latvian'),
    P('440', 'Lituania', 'LTU', 'europa', 'lithuania|lithuanian'),
    P('246', 'Finlandia', 'FIN', 'europa', 'finland|finnish'),
    P('208', 'Dinamarca', 'DNK', 'europa', 'denmark|danish'),
    P('156', 'China', 'CHN', 'asia-oriental', 'china|chinese|beijing|xi jinping'),
    P('158', 'Taiwán', 'TWN', 'asia-oriental', 'taiwan|taiwanese|taipei'),
    P('408', 'Corea del Norte', 'PRK', 'asia-oriental', 'north korea|north korean|kim jong un|pyongyang|dprk'),
    P('410', 'Corea del Sur', 'KOR', 'asia-oriental', 'south korea|south korean|seoul'),
    P('392', 'Japón', 'JPN', 'asia-oriental', 'japan|japanese|tokyo'),
    P('608', 'Filipinas', 'PHL', 'asia-oriental', 'philippines|philippine|filipino|manila'),
    P('104', 'Myanmar', 'MMR', 'asia-oriental', 'myanmar|burma|rohingya'),
    P('704', 'Vietnam', 'VNM', 'asia-oriental', 'vietnam|vietnamese'),
    P('764', 'Tailandia', 'THA', 'asia-oriental', 'thailand|thai'),
    P('116', 'Camboya', 'KHM', 'asia-oriental', 'cambodia|cambodian'),
    P('360', 'Indonesia', 'IDN', 'asia-oriental', 'indonesia|indonesian'),
    P('356', 'India', 'IND', 'asia-sur', 'india|indian|modi|new delhi'),
    P('586', 'Pakistán', 'PAK', 'asia-sur', 'pakistan|pakistani|islamabad'),
    P('004', 'Afganistán', 'AFG', 'asia-sur', 'afghanistan|afghan|taliban|kabul'),
    P('050', 'Bangladés', 'BGD', 'asia-sur', 'bangladesh|bangladeshi'),
    P('144', 'Sri Lanka', 'LKA', 'asia-sur', 'sri lanka|sri lankan'),
    P('524', 'Nepal', 'NPL', 'asia-sur', 'nepal|nepali'),
    P('729', 'Sudán', 'SDN', 'africa', 'sudan|sudanese|darfur|el fasher|khartoum', 'Sudán y Cuerno de África'),
    P('728', 'Sudán del Sur', 'SSD', 'africa', 'south sudan|south sudanese', 'Sudán y Cuerno de África'),
    P('231', 'Etiopía', 'ETH', 'africa', 'ethiopia|ethiopian|tigray|addis ababa', 'Sudán y Cuerno de África'),
    P('232', 'Eritrea', 'ERI', 'africa', 'eritrea|eritrean', 'Sudán y Cuerno de África'),
    P('706', 'Somalia', 'SOM', 'africa', 'somalia|somali|mogadishu|al-shabaab', 'Sudán y Cuerno de África'),
    P('180', 'RD Congo', 'COD', 'africa', 'congo|congolese|drc|goma|kinshasa|m23', 'Grandes Lagos'),
    P('646', 'Ruanda', 'RWA', 'africa', 'rwanda|rwandan|kagame', 'Grandes Lagos'),
    P('800', 'Uganda', 'UGA', 'africa', 'uganda|ugandan', 'Grandes Lagos'),
    P('108', 'Burundi', 'BDI', 'africa', 'burundi', 'Grandes Lagos'),
    P('466', 'Malí', 'MLI', 'africa', 'mali|malian|bamako', 'Sahel'),
    P('562', 'Níger', 'NER', 'africa', 'niger|niamey', 'Sahel'),
    P('854', 'Burkina Faso', 'BFA', 'africa', 'burkina faso|burkinabe', 'Sahel'),
    P('148', 'Chad', 'TCD', 'africa', 'chadian', 'Sahel'),
    P('566', 'Nigeria', 'NGA', 'africa', 'nigeria|nigerian|abuja|lagos', 'África Occidental'),
    P('434', 'Libia', 'LBY', 'africa', 'libya|libyan|tripoli', 'Norte de África'),
    P('818', 'Egipto', 'EGY', 'africa', 'egypt|egyptian|cairo', 'Norte de África'),
    P('788', 'Túnez', 'TUN', 'africa', 'tunisia|tunisian', 'Norte de África'),
    P('012', 'Argelia', 'DZA', 'africa', 'algeria|algerian', 'Norte de África'),
    P('504', 'Marruecos', 'MAR', 'africa', 'morocco|moroccan', 'Norte de África'),
    P('732', 'Sáhara Occidental', 'ESH', 'africa', 'western sahara', 'Norte de África'),
    P('710', 'Sudáfrica', 'ZAF', 'africa', 'south africa|south african|ramaphosa', 'África Austral'),
    P('404', 'Kenia', 'KEN', 'africa', 'kenya|kenyan|nairobi', 'África Oriental'),
    P('508', 'Mozambique', 'MOZ', 'africa', 'mozambique', 'África Austral'),
    P('716', 'Zimbabue', 'ZWE', 'africa', 'zimbabwe', 'África Austral'),
    P('120', 'Camerún', 'CMR', 'africa', 'cameroon', 'África Central'),
    P('484', 'México', 'MEX', 'america-latina', 'mexico|mexican|mexicans|sheinbaum|pemex'),
    P('862', 'Venezuela', 'VEN', 'america-latina', 'venezuela|venezuelan|maduro|caracas'),
    P('192', 'Cuba', 'CUB', 'america-latina', 'cuba|cuban|havana'),
    P('170', 'Colombia', 'COL', 'america-latina', 'colombia|colombian|bogota'),
    P('076', 'Brasil', 'BRA', 'america-latina', 'brazil|brazilian|lula|bolsonaro'),
    P('032', 'Argentina', 'ARG', 'america-latina', 'argentina|argentine|milei'),
    P('332', 'Haití', 'HTI', 'america-latina', 'haiti|haitian'),
    P('218', 'Ecuador', 'ECU', 'america-latina', 'ecuador|ecuadorian'),
    P('604', 'Perú', 'PER', 'america-latina', 'peru|peruvian'),
    P('152', 'Chile', 'CHL', 'america-latina', 'chile|chilean'),
    P('068', 'Bolivia', 'BOL', 'america-latina', 'bolivia|bolivian'),
    P('558', 'Nicaragua', 'NIC', 'america-latina', 'nicaragua|nicaraguan'),
    P('340', 'Honduras', 'HND', 'america-latina', 'honduras|honduran'),
    P('320', 'Guatemala', 'GTM', 'america-latina', 'guatemala|guatemalan'),
    P('222', 'El Salvador', 'SLV', 'america-latina', 'el salvador|salvadoran|bukele'),
    P('591', 'Panamá', 'PAN', 'america-latina', 'panama|panamanian'),
    P('328', 'Guyana', 'GUY', 'america-latina', 'guyana'),
    P('840', 'Estados Unidos', 'USA', 'eeuu', 'united states|u.s.|usa|american|americans|trump|white house|pentagon|congress'),
    P('124', 'Canadá', 'CAN', 'otros', 'canada|canadian'),
    P('304', 'Groenlandia', 'GRL', 'otros', 'greenland'),
    P('036', 'Australia', 'AUS', 'otros', 'australia|australian'),
])

# Reloj del Juicio Final. El Bulletin lo anuncia cada enero: actualizar aquí.
RELOJ = dict(
    segundos=85, fecha='2026-01-27',
    fuente='Bulletin of the Atomic Scientists',
    url='https://thebulletin.org/doomsday-clock/',
    historia=[[1947, 420], [1949, 180], [1953, 120], [1960, 420], [1963, 720], [1968, 420],
              [1969, 600], [1972, 720], [1974, 540], [1980, 420], [1981, 240], [1984, 180],
              [1988, 360], [1990, 600], [1991, 1020], [1995, 840], [1998, 540], [2002, 420],
              [2007, 300], [2010, 360], [2012, 300], [2015, 180], [2017, 150], [2018, 120],
              [2020, 100], [2023, 90], [2025, 89], [2026, 85]],
)

ARSENALES = dict(
    fecha='enero de 2026', fuente='SIPRI Yearbook 2026', url='https://www.sipri.org/yearbook/2026/08',
    total=12187,
    paises=[['Rusia', 5420], ['Estados Unidos', 5042], ['China', 620], ['Francia', 370],
            ['Reino Unido', 225], ['India', 190], ['Pakistán', 170], ['Israel', 90],
            ['Corea del Norte', 60]],
)

# Lámina "Mientras tanto". Gaza se actualiza sola; lo demás es manual, con fecha.
MIENTRAS_TANTO = [
    dict(id='gaza', lugar='Gaza, Palestina', pais='275', cifra=74820, fecha='2026-12-08',
         etiqueta='personas muertas registradas',
         fuente='Ministerio de Salud de Gaza', url='https://data.techforpalestine.org/',
         califican='Comisión de Investigación de la ONU (septiembre de 2025).',
         estado='La Corte Internacional de Justicia no ha resuelto el fondo del caso de Sudáfrica. Israel y Estados Unidos rechazan la acusación.',
         nota='Cifra mínima: solo cuenta muertes directas registradas.', auto='techforpalestine'),
    dict(id='darfur', lugar='El Fasher, Darfur, Sudán', pais='729', cifra=60000, fecha='2026-10-07',
         etiqueta='personas muertas (mejor estimación)',
         fuente='Uppsala Conflict Data Program, con datos del laboratorio humanitario de Yale',
         url='https://ucdp.uu.se/',
         califican='Estados Unidos (enero de 2025). La misión de la ONU reportó "rasgos de genocidio" (febrero de 2026).',
         estado='No existe un conteo fiable de toda la guerra.',
         nota='La ONU confirmó al menos 6,000 muertes en los primeros tres días.', auto=''),
]

# Crisis que quieres señalar aunque no tengan mercado. Ej.: dict(lugar='...', nota='...')
SIN_MERCADO = []

# Servicios que redactan los textos, en orden de preferencia:
# (nombre, URL, modelo, variable con la llave, fecha desde la que redacta; la fecha se muestra en la metodología).
# GitHub Models contesta "OK" sin JSON en todas las corridas desde el 10-12-2026; se quitó de la lista el 27-12-2026.
# Groq con openai/gpt-oss-120b está en la lista desde el 10-12-2026 (commit a921944).
PROVEEDORES = [
    ('Groq', 'https://api.groq.com/openai/v1/chat/completions', 'openai/gpt-oss-120b', 'GROQ_API_KEY', '2026-12-10'),
]
LOTE = 6
MAX_LLAMADAS = 4
# Capa gratuita de Groq para openai/gpt-oss-120b (console.groq.com/docs/rate-limits, 27-12-2026): 8 mil tokens por
# minuto, por organización. Antes de cada llamada se espera lo necesario para que, en cualquier minuto, los tokens
# de las llamadas hechas más los previstos para la siguiente no pasen del límite con margen (build.espera_para_llamar).
TOKENS_POR_MINUTO = 8000
MARGEN_TOKENS = 0.75          # se usa como máximo esta parte del límite por minuto
TOKENS_SI_NO_SE_SABE = 4000   # si la respuesta no trae el uso, se supone una llamada grande


# ---------- Titulares (la tira de noticias) ----------
# Fuentes RSS. Quita o agrega líneas; el nombre es el que se ve en la tira.
FUENTES_TITULARES = [
    ('La Jornada', 'https://www.jornada.com.mx/rss/mundo.xml?v=1'),
    ('teleSUR', 'https://www.telesurtv.net/feed/'),
    ('Democracy Now!', 'https://www.democracynow.org/democracynow.rss'),  # en inglés; el RSS en español (/es/democracynow.rss) va con días de retraso
    ('BBC Mundo', 'https://feeds.bbci.co.uk/mundo/rss.xml'),
    ('Al Jazeera', 'https://www.aljazeera.com/xml/rss/all.xml'),
    ('Middle East Eye', 'https://www.middleeasteye.net/rss'),
    ('Africanews', 'https://www.africanews.com/feed/rss'),
]
TITULARES_HORAS = 48        # antigüedad máxima de un titular
TITULARES_POR_FUENTE = 3
TITULARES_MAX = 18
FOTOS = True                # busca la foto que cada medio publica con su nota
FOTOS_SEGUNDOS = 60         # tiempo máximo por ciclo para buscarlas

# Un titular entra si menciona un país del tablero (que no sea solo EE.UU.) o uno de estos temas.
TITULARES_TEMAS = ['nuclear', 'nucleares', 'atomic', 'atómica', 'atómico', 'atómicas', 'missile', 'missiles', 'misil',
                   'misiles', 'genocide', 'genocidio', 'ceasefire', 'alto el fuego',
                   'cese al fuego', 'airstrike', 'airstrikes', 'bombardeo', 'bombardeos',
                   'coup', 'golpe de estado', 'famine', 'hambruna', 'world war',
                   'guerra mundial', 'sanctions', 'sanciones', 'invasion', 'invasión',
                   'pandemic', 'pandemia']
# Y nunca entra si trae una de estas palabras.
TITULARES_VETO = ['football', 'soccer', 'cup', 'league', 'fútbol', 'futbol', 'world cup', 'copa mundial',
                  'copa del mundo', 'champions', 'premier league', 'nba', 'nfl', 'mlb', 'f1',
                  'fórmula 1', 'tennis', 'tenis', 'cricket', 'olympics', 'juegos olímpicos',
                  'oscars', 'academy awards', 'premios óscar', 'premios oscar', 'grammy',
                  'netflix', 'box office', 'taquilla', 'movie', 'film', 'película',
                  'celebrity', 'cantante', 'singer', 'grand theft auto', 'video game',
                  'videojuego', 'horóscopo']
IGNORAR_ES = ['nuevo méxico', 'golfo de méxico', 'grandes lagos']

# Palabras en español para reconocer países en titulares (el nombre del país ya cuenta).
CLAVES_ES = {
    '364': 'iraní|iraníes|teherán', '376': 'israelí|israelíes',
    '275': 'palestino|palestina|palestinos|palestinas|cisjordania|hamás',
    '422': 'libanés|libanesa|hezbolá', '760': 'sirio|siria|sirios|damasco',
    '887': 'yemení|hutí|hutíes', '368': 'iraquí|iraquíes|bagdad',
    '682': 'saudí|saudita|saudíes|riad', '792': 'turco|turca|turcos',
    '643': 'ruso|rusa|rusos|rusas|moscú', '804': 'ucraniano|ucraniana|ucranianos|kiev',
    '276': 'alemán|alemana', '250': 'francés|francesa', '826': 'británico|británica|londres',
    '156': 'chino|china|chinos|pekín', '158': 'taiwanés|taiwanesa',
    '408': 'norcoreano|norcoreana|pionyang', '410': 'surcoreano|surcoreana|seúl',
    '392': 'japonés|japonesa|tokio', '586': 'pakistaní|paquistaní|paquistán',
    '004': 'afgano|afgana|afganos|talibán|talibanes',
    '729': 'sudanés|sudanesa|jartum', '231': 'etíope', '706': 'somalí',
    '180': 'congoleño|congoleña|república democrática del congo',
    '566': 'nigeriano|nigeriana', '434': 'libio', '818': 'egipcio|egipcia|el cairo',
    '710': 'sudafricano|sudafricana', '484': 'mexicano|mexicana|mexicanos',
    '862': 'venezolano|venezolana|venezolanos', '192': 'cubano|cubana|cubanos|la habana',
    '170': 'colombiano|colombiana|bogotá|petro', '076': 'brasileño|brasileña',
    '032': 'argentino|argentina|argentinos', '332': 'haitiano|haitiana|haitianos',
    '218': 'ecuatoriano|ecuatoriana', '604': 'peruano|peruana', '152': 'chileno|chilena',
    '068': 'boliviano|boliviana', '558': 'nicaragüense', '340': 'hondureño|hondureña',
    '320': 'guatemalteco|guatemalteca', '222': 'salvadoreño|salvadoreña',
    '840': 'estadounidense|estadounidenses|ee.uu.|ee. uu.|casa blanca|pentágono|washington',
}


# ---------- Cuotas destacadas ----------
# Dos grupos: política del Sur global (mercados que solo nombran países del Sur) y política
# exterior del Norte global (un país del Norte junto a otro país). El Norte sigue la lista de
# economías desarrolladas de la UNCTAD: Norteamérica, Europa, Israel, Japón, Corea del Sur,
# Australia. Todo país que no esté aquí cuenta como Sur.
NORTE_GLOBAL = [
    '840', '124', '304',                                    # Estados Unidos, Canadá, Groenlandia
    '643', '804', '112', '616', '276', '250', '826', '348',  # Rusia, Ucrania, Bielorrusia, Polonia, Alemania, Francia, Reino Unido, Hungría
    '498', '688', '233', '428', '440', '246', '208',         # Moldavia, Serbia, Estonia, Letonia, Lituania, Finlandia, Dinamarca
    '376', '392', '410', '036',                             # Israel, Japón, Corea del Sur, Australia
]
DESTACADAS_POR_GRUPO = 4


# ---------- Lista de lectura ----------
# (autor, título, año de la primera edición, una línea de por qué)
LECTURAS = [
    ('Clásicos anticoloniales', [
        ('C. L. R. James', 'Los jacobinos negros', 1938,
         'La Revolución haitiana: personas esclavizadas que vencieron a Francia.'),
        ('Aimé Césaire', 'Discurso sobre el colonialismo', 1950,
         'Corto y feroz. Sostiene que el colonialismo también embrutece a quien coloniza.'),
        ('Frantz Fanon', 'Piel negra, máscaras blancas', 1952,
         'Qué le hace el racismo colonial a la cabeza de quien lo vive.'),
        ('Albert Memmi', 'Retrato del colonizado', 1957,
         'Los dos lados de la relación colonial, vistos desde Túnez.'),
        ('Frantz Fanon', 'Los condenados de la tierra', 1961,
         'Violencia colonial y descolonización, escrito durante la guerra de Argelia.'),
        ('Kwame Nkrumah', 'Neocolonialismo: última etapa del imperialismo', 1965,
         'Cómo se sigue mandando sobre un país independiente a través de su economía.'),
    ]),
    ('El saqueo y sus cuentas', [
        ('Eric Williams', 'Capitalismo y esclavitud', 1944,
         'Sostiene que la esclavitud del Caribe ayudó a financiar la industria británica.'),
        ('Eduardo Galeano', 'Las venas abiertas de América Latina', 1971,
         'Cinco siglos de extracción en América Latina, escrito para leerse de corrido.'),
        ('Walter Rodney', 'De cómo Europa subdesarrolló a África', 1972,
         'El atraso de África como resultado de la trata y el colonialismo, no como punto de partida.'),
        ('Ruy Mauro Marini', 'Dialéctica de la dependencia', 1973,
         'Teoría de la dependencia: por qué la periferia no «alcanza» al centro.'),
        ('Samir Amin', 'El eurocentrismo', 1988,
         'Contra la idea de que la historia de Europa es la medida de todas las demás.'),
        ('Mike Davis', 'Los holocaustos de la era victoriana tardía', 2001,
         'Las hambrunas de fines del siglo XIX en India, China y Brasil, y el papel de los imperios.'),
    ]),
    ('Teoría poscolonial y decolonial', [
        ('Edward W. Said', 'Orientalismo', 1978,
         'Cómo Occidente construyó un «Oriente» a la medida de su dominio.'),
        ('Ngũgĩ wa Thiong’o', 'Descolonizar la mente', 1986,
         'La lengua como campo de batalla: por qué dejó de escribir en inglés.'),
        ('Gayatri Chakravorty Spivak', '¿Puede hablar el subalterno?', 1988,
         'Quién habla por quién, y qué voces quedan fuera incluso de la crítica.'),
        ('Dipesh Chakrabarty', 'Al margen de Europa', 2000,
         'Pensar la historia sin poner a Europa como modelo universal.'),
        ('Aníbal Quijano', 'Colonialidad del poder, eurocentrismo y América Latina', 2000,
         'La raza como forma de clasificar al mundo que sobrevivió al fin de las colonias.'),
        ('Achille Mbembe', 'Necropolítica', 2003,
         'El poder entendido como decidir quién puede vivir y quién debe morir.'),
        ('Silvia Rivera Cusicanqui', 'Ch’ixinakax utxiwa', 2010,
         'Descolonizar como práctica y no solo como discurso académico, desde Bolivia.'),
    ]),
    ('México y América Latina', [
        ('Pablo González Casanova', 'Sociología de la explotación', 1969,
         'Incluye su idea del colonialismo interno: la colonia que sigue dentro del país.'),
        ('Guillermo Bonfil Batalla', 'México profundo', 1987,
         'El México de raíz mesoamericana, negado por el proyecto nacional.'),
        ('Enrique Dussel', '1492: El encubrimiento del Otro', 1992,
         'Sostiene que la modernidad europea empieza con la conquista de América.'),
        ('Arturo Escobar', 'La invención del Tercer Mundo', 1995,
         'El «desarrollo» como discurso que fabricó al Tercer Mundo.'),
    ]),
    ('El mundo que cubre este boletín', [
        ('Mahmood Mamdani', 'Ciudadano y súbdito', 1996,
         'La herencia del gobierno colonial en los Estados africanos de hoy.'),
        ('Ilan Pappé', 'La limpieza étnica de Palestina', 2006,
         'Sostiene, con archivos y testimonios, que la expulsión de 1948 fue planeada.'),
        ('Vijay Prashad', 'Las naciones oscuras', 2007,
         'El Tercer Mundo como proyecto político, de Bandung a su derrota.'),
        ('Daniel Immerwahr', 'Cómo ocultar un imperio', 2019,
         'Los territorios y las bases de Estados Unidos que no salen en su mapa.'),
        ('Vincent Bevins', 'El método Yakarta', 2020,
         'Las matanzas anticomunistas de la Guerra Fría, de Indonesia a América Latina.'),
        ('Rashid Khalidi', 'Palestina: cien años de colonialismo y resistencia', 2020,
         'Un siglo de historia palestina contado por un historiador y su familia.'),
    ]),
]

# Una línea por sector para quien llega sin contexto. Sale debajo del título de cada sector.
SECTOR_NOTAS = {
    'nuclear': 'Bombas atómicas, pruebas y tratados: lo que podría acabar con todo de un golpe.',
    'asia-occidental': 'Lo que la prensa suele llamar «Medio Oriente»: Irán, Israel, Palestina, Yemen, Siria y el golfo Pérsico.',
    'europa': 'La guerra de Rusia en Ucrania y lo que arrastra en el resto de Europa.',
    'asia-oriental': 'China, Taiwán, las dos Coreas, Japón y Filipinas.',
    'asia-sur': 'India, Pakistán, Bangladés y sus vecinos.',
    'africa': 'Sudán, el Cuerno de África, el Congo y el resto del continente. Es de lo que menos se apuesta.',
    'america-latina': 'Lo que EE.UU. hace o amenaza con hacer en México, Cuba, Venezuela y el resto de la región.',
    'eeuu': 'Las guerras, aranceles y decisiones de Washington que pegan fuera de sus fronteras.',
    'economia': 'Petróleo, recesiones y deudas: cuando la catástrofe llega por el bolsillo.',
    'ia': 'Inteligencia artificial y otros riesgos de la tecnología.',
    'pandemias': 'Epidemias, clima extremo y desastres.',
    'otros': 'Lo que no cabe en los demás sectores.',
}
