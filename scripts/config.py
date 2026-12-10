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
MAX_EVENTOS_POR_SECTOR = 14
MAX_PAGINAS = 4                # páginas de 100 eventos por etiqueta
MIN_EVENTOS_PARA_PUBLICAR = 8  # con menos, se conserva el último dato bueno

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
    ('ia', ['ai', 'agi', 'artificial intelligence', 'superintelligence', 'openai', 'anthropic']),
    ('pandemias', ['pandemic', 'bird flu', 'h5n1', 'outbreak', 'virus', 'measles', 'hurricane',
                   'earthquake', 'climate', 'hottest year', 'famine', 'wildfire', 'wildfires',
                   'volcano', 'tsunami', 'flood', 'floods']),
    ('economia', ['fed', 'federal reserve', 'interest rate', 'interest rates', 'rate cut',
                  'recession', 'inflation', 'cpi', 'oil', 'crude', 'brent', 'wti', 'opec',
                  'tariff', 'tariffs', 'gdp', 'gold', 'wheat', 'food prices', 'debt ceiling',
                  'unemployment', 'default']),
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
    P('887', 'Yemen', 'YEM', 'asia-occidental', 'yemen|yemeni|houthi|houthis'),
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
    P('804', 'Ucrania', 'UKR', 'europa', 'ukraine|ukrainian|ukrainians|zelensky|zelenskyy|kyiv|crimea|donbas'),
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

# Modelo de GitHub Models para los textos. Si falla, el tablero sale con el texto original.
MODELO = 'openai/gpt-4.1'
LOTE = 6
MAX_LLAMADAS = 4
