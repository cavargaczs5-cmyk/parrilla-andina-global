import re
import urllib.request
from collections import defaultdict

URLS = [
    "https://raw.githubusercontent.com/JMigue85/IPTV-SV/refs/heads/main/IPTVSV.m3u",
    "https://iptv-org.github.io/iptv/languages/spa.m3u",
    "https://www.tdtchannels.com/lists/tv.m3u8",
    "https://www.m3u.cl/lista/total.m3u"
]

EPG_HEADER = '#EXTM3U x-tvg-url="https://iptv-epg.org/files/epg-pertbrfdhx.xml,https://iptv-epg.org/files/epg-hn.xml,https://iptv-epg.org/files/epg-ni.xml,https://iptv-epg.org/files/epg-pa.xml,http://epg.locomotiontv.com/guia.xml,https://www.tdtchannels.com/epg/TV.xml.gz"'

MARCAS_Y_PLATAFORMAS = {
    "HBO": ["hbo", "hbo 2", "hbo family", "hbo plus", "hbo+", "hbo signature", "hbo mundi", "hbo pop", "hbo xtreme"],
    "Warner TV": ["warner", "tnt", "tnt series", "tnt novelas", "space", "tcm", "cinemax"],
    "Universal": ["universal tv", "universal premiere", "universal cinema", "universal comedy", "universal crime", "studio universal", "syfy", "usa network", "e!"],
    "FOX y Star": ["star channel", "fx", "cinecanal", "star life", "fox", "fox sports", "fox deportes"],
    "Sony": ["sony channel", "sony movies", "sony one", "cine sony", "axn"],
    "Paramount": ["paramount", "comedy central", "mtv", "vh1"],
    "AMC Networks": ["amc", "sundance", "el gourmet", "film&arts", "film & arts", "europa europa"],
    "A&E Networks": ["a&e", "history", "h2", "lifetime"],
    "ESPN": ["espn"],
    "TNT Sports": ["tnt sports"],
    "DSports": ["dsports", "directv sports"],
    "beIN Sports": ["bein sports"],
    "DAZN": ["dazn"],
    "Eurosport": ["eurosport"],
    "Sky Sports": ["sky sports"],
    "TyC Sports": ["tyc sports"],
    "Win Sports": ["win sports", "win+"],
    "Claro Sports": ["claro sports", "canal claro", "claro cinema", "claro musica"],
    "Disney": ["disney channel", "disney jr", "disney junior", "disney xd"],
    "Nickelodeon": ["nickelodeon", "nick jr", "teennick", "nickmusic", "nick"],
    "Cartoon Network": ["cartoon network", "cartoonito", "tooncast"],
    "Discovery Kids": ["discovery kids"],
    "BabyTV": ["babytv", "baby tv"],
    "Discovery": ["discovery", "tlc", "home & health", "animal planet", "hgtv", "food network", "investigation discovery"],
    "National Geographic": ["national geographic", "nat geo"],
    "BBC": ["bbc earth", "bbc news", "bbc world", "bbc series", "bbc drama"],
    "Odisea e Historia": ["odisea", "historia"],
    "CNN": ["cnn"],
    "DW": ["dw espanol", "dw español", "dw english", "dw"],
    "France 24": ["france 24"],
    "RT": ["rt noticias", "rt en espanol", "rt en español", "rt news"],
    "Al Jazeera": ["al jazeera"],
    "Euronews": ["euronews"],
    "Bloomberg y CNBC": ["bloomberg", "cnbc"],
    "Sky News": ["sky news"],
    "Pluto TV": ["pluto tv", "plu-"],
    "Samsung TV Plus": ["samsung tv", "stvp-"],
    "LG Channels": ["lg 1", "lg channels"],
    "Rakuten TV": ["rakuten"],
    "ViX": ["vix"],
    "Runtime": ["runtime", "run:time"],
    "Tubi": ["tubi"],
    "Plex": ["plex"],
    "FreeTV": ["freetv", "free tv"],
    "Canela TV": ["canela"],
    "Telemundo": ["telemundo"],
    "Univision": ["univision", "unimas", "unimás", "galavision", "galavisión", "tudn"],
    "Televisa": ["las estrellas", "canal 5", "tlnovelas", "distrito comedia", "de pelicula", "de película", "unicable", "bandamax", "telehit"],
    "TV Azteca": ["azteca uno", "azteca 7", "azteca internacional", "az corazon", "azcorazon", "az cinema", "az mundo", "clic tv"],
    "Atresmedia": ["antena 3", "atreseries", "atrescine", "hola! tv", "hola! play", "mega", "neox", "nova"],
    "Mediaset": ["telecinco", "cuatro", "cincomas", "divinity", "energy", "be mad", "boing"],
    "RTVE": ["tve", "la 1", "la 2", "canal 24 horas", "24h", "star tve", "tve star", "teledeporte", "clan"],
    "Telefe": ["telefe"],
    "El Trece": ["el trece", "eltrece"],
    "Caracol y RCN": ["caracol", "rcn"],
    "Globo": ["globo"]
}

ISO_PAISES = {
    "ec": "Ecuador", "ar": "Argentina", "bo": "Bolivia", "br": "Brasil", "ca": "Canadá",
    "cl": "Chile", "co": "Colombia", "cr": "Costa Rica", "cu": "Cuba", "do": "República Dominicana",
    "sv": "El Salvador", "gt": "Guatemala", "gy": "Guyana", "ht": "Haití", "hn": "Honduras",
    "jm": "Jamaica", "mx": "México", "ni": "Nicaragua", "pa": "Panamá", "py": "Paraguay",
    "pe": "Perú", "pr": "Puerto Rico", "sr": "Surinam", "tt": "Trinidad y Tobago",
    "us": "Estados Unidos", "uy": "Uruguay", "ve": "Venezuela", "al": "Albania", "de": "Alemania",
    "ad": "Andorra", "at": "Austria", "be": "Bélgica", "by": "Bielorrusia", "ba": "Bosnia y Herzegovina",
    "bg": "Bulgaria", "hr": "Croacia", "dk": "Dinamarca", "sk": "Eslovaquia", "si": "Eslovenia",
    "es": "España", "ee": "Estonia", "fi": "Finlandia", "fr": "Francia", "gr": "Grecia",
    "nl": "Países Bajos", "hu": "Hungría", "ie": "Irlanda", "is": "Islandia", "it": "Italia",
    "lv": "Letonia", "lt": "Lituania", "lu": "Luxemburgo", "mk": "Macedonia del Norte", "mt": "Malta",
    "md": "Moldavia", "mc": "Mónaco", "me": "Montenegro", "no": "Noruega", "pl": "Polonia",
    "pt": "Portugal", "gb": "Reino Unido", "uk": "Reino Unido", "cz": "República Checa",
    "ro": "Rumania", "ru": "Rusia", "sm": "San Marino", "rs": "Serbia", "se": "Suecia",
    "ch": "Suiza", "ua": "Ucrania", "va": "Ciudad del Vaticano", "sa": "Arabia Saudita",
    "am": "Armenia", "az": "Azerbaiyán", "bh": "Baréin", "bd": "Bangladés", "cn": "China",
    "cy": "Chipre", "kp": "Corea del Norte", "kr": "Corea del Sur", "ae": "Emiratos Árabes Unidos",
    "ph": "Filipinas", "ge": "Georgia", "hk": "Hong Kong", "in": "India", "id": "Indonesia",
    "iq": "Irak", "ir": "Irán", "il": "Israel", "jp": "Japón", "jo": "Jordania",
    "kz": "Kazajistán", "lb": "Líbano", "my": "Malasia", "qa": "Catar", "sg": "Singapur",
    "sy": "Siria", "th": "Tailandia", "tw": "Taiwán", "tr": "Turquía", "uz": "Uzbekistán",
    "vn": "Vietnam", "dz": "Argelia", "ao": "Angola", "cm": "Camerún", "eg": "Egipto",
    "et": "Etiopía", "gh": "Ghana", "ke": "Kenia", "ma": "Marruecos", "mz": "Mozambique",
    "ng": "Nigeria", "sn": "Senegal", "za": "Sudáfrica", "tn": "Túnez", "au": "Australia",
    "fj": "Fiyi", "nz": "Nueva Zelanda", "pg": "Papúa Nueva Guinea"
}

REGIONES_LOCALES = {
    "Ecuador": ["guayas", "manabi", "manabí", "azuay", "pichincha", "loja", "el oro", "cotopaxi", "tungurahua", "chimborazo", "imbabura", "esmeraldas", "los rios", "los ríos", "santo domingo", "orellana", "cuenca", "guayaquil", "quito", "machala", "riobamba", "latacunga", "ambato"],
    "Colombia": ["antioquia", "valle del cauca", "santander", "bogota", "bogotá", "medellin", "medellín", "cali", "barranquilla", "cartagena", "cundinamarca", "quindio", "quindío", "ibague", "ibagué", "bolivar", "bolívar", "caribe", "eje cafetero", "san andres", "san andrés", "casanare", "valledupar", "caldas", "cucuta", "cúcuta"],
    "Chile": ["valparaiso", "valparaíso", "biobio", "biobío", "araucania", "araucanía", "coquimbo", "maule", "los lagos", "aysen", "aysén", "magallanes", "atacama", "ñuble", "nuble", "o'higgins", "santiago", "concepcion", "concepción", "temuco", "punta arenas", "iquique", "antofagasta", "chiloe", "chiloé"],
    "España": ["andalucia", "andalucía", "cataluna", "cataluña", "madrid", "valencia", "valenciana", "galicia", "pais vasco", "país vasco", "canarias", "murcia", "castilla", "extremadura", "aragon", "aragón", "asturias", "baleares", "illes balears", "cantabria", "navarra", "la rioja", "ceuta", "melilla", "malaga", "málaga", "sevilla", "cadiz", "cádiz", "cordoba", "córdoba", "granada", "alicante", "zaragoza", "bilbao", "vizcaya"],
    "Argentina": ["misiones", "santa cruz", "jujuy", "corrientes", "neuquen", "neuquén", "santiago del estero", "tucuman", "tucumán", "mendoza", "formosa", "chubut", "buenos aires", "cordoba", "córdoba", "santa fe", "salta", "san juan", "entre rios", "entre ríos", "la pampa", "chaco", "san luis", "rioja", "patagonia"],
    "México": ["cdmx", "edomex", "veracruz", "guanajuato", "chihuahua", "juarez", "juárez", "san luis potosi", "queretaro", "querétaro", "nayarit", "quintana roo", "sonora", "baja california", "aguascalientes", "tamaulipas", "durango", "yucatan", "yucatán", "puebla", "nuevo leon", "monterrey", "jalisco", "guadalajara", "sinaloa", "culiacan", "chiapas", "oaxaca", "michoacan"],
    "Perú": ["arequipa", "lima", "junin", "junín", "huancayo", "ica", "loreto", "yurimaguas", "san martin", "tarapoto", "cajamarca", "ucayali", "cusco", "satipo", "piura", "lambayeque", "chiclayo", "tacna", "ancash", "ayacucho", "pasco"]
}
def limpiar_nombre(nombre):
    nombre = re.sub(r'\s*\((?:1080p|720p|576p|540p|480p|432p|406p|404p|360p|288p|240p|SD|HD|FHD|UHD|4K|Nacional|Local|Internacional|ES|EN|PT|FR|IT|DE|SUB|IA DUB|Auto|Twitch|YouTube|Dailymotion|Kick)\)', '', nombre, flags=re.IGNORECASE)
    nombre = re.sub(r'\s*\[(?:Geo-blocked|Not 24/7|No 24/7|Not 24\.7|No 24\.7|No 24/|Opc\.?\s*\d+|V\d+|EN/LAT|Twitch|YouTube|Dailymotion|Kick|Inestable|Auto|1080p|720p|SUB)\]', '', nombre, flags=re.IGNORECASE)
    nombre = re.sub(r'\b(?:GEO\s*CAT|GEO|HD|SD|FHD)\b', '', nombre)
    nombre = re.sub(r'\s+', ' ', nombre).strip(" -|•")
    return nombre if nombre else "Canal Sin Nombre"

def limpiar_tvg_id(tvg_id):
    if not tvg_id:
        return ""
    return tvg_id.split("@")[0].strip()

def calcular_calidad(url, headers):
    score = 0
    u = url.lower()
    if u.startswith("https://"):
        score += 50
    cdns = ["cloudfront.net", "akamaized.net", "mdstrm.com", "rudo.video", "dps.live", "amagi.tv", "wurl.tv", "wurl.com", "otteravision.com", "streamlock.net", "flumotion", "rtve.es", "3catdirectes.cat", "eitb.eus"]
    if any(cdn in u for cdn in cdns):
        score += 40
    if re.search(r'http://\d+\.\d+\.\d+\.\d+:\d+', u):
        score -= 60
    if headers:
        score += 10
    if "1080" in u or "hd" in u or "alta" in u:
        score += 15
    return score

def detectar_marca(nombre_limpio, tvg_id_limpio, url, grupo_orig):
    texto = f"{nombre_limpio} {tvg_id_limpio} {grupo_orig}".lower()
    if "plu-" in url.lower() or "pluto" in texto:
        return "Pluto TV"
    if "stvp-" in url.lower() or "samsung" in texto:
        return "Samsung TV Plus"
    for marca, keywords in MARCAS_Y_PLATAFORMAS.items():
        for kw in keywords:
            if re.search(rf'(?:^|\b|\W){re.escape(kw)}(?:$|\b|\W)', texto):
                return marca
    return None

def detectar_pais(tvg_id_limpio, nombre_limpio, grupo_orig):
    # Nivel 1: Código ISO en tvg-id
    if "." in tvg_id_limpio:
        iso = tvg_id_limpio.split(".")[-1].lower()
        if iso in ISO_PAISES:
            return ISO_PAISES[iso]
    # Nivel 2: Nombre o grupo original
    texto_busqueda = f"{nombre_limpio} {grupo_orig}".lower()
    for pais in set(ISO_PAISES.values()):
        if re.search(rf'\b{re.escape(pais.lower())}\b', texto_busqueda):
            return pais
    if "tdtchannels" in texto_busqueda or any(x in texto_busqueda for x in ["españa", "espana", "andalucia", "cataluna", "cataluña", "galicia", "pais vasco", "país vasco", "valenciana", "canarias", "baleares", "asturias", "cantabria", "navarra", "extremadura", "murcia", "castilla"]):
        return "España"
    if "el salvador" in texto_busqueda or "tcs" in texto_busqueda:
        return "El Salvador"
    if "rep. dominicana" in texto_busqueda or "republica dominicana" in texto_busqueda or "dominicana" in texto_busqueda:
        return "República Dominicana"
    if "costa rica" in texto_busqueda:
        return "Costa Rica"
    if "puerto rico" in texto_busqueda:
        return "Puerto Rico"
    # Nivel 3: Regiones locales
    for pais, regs in REGIONES_LOCALES.items():
        for reg in regs:
            if re.search(rf'\b{re.escape(reg)}\b', texto_busqueda):
                return pais
    return None
def detectar_tematica(nombre_limpio, grupo_orig):
    texto = f"{nombre_limpio} {grupo_orig}".lower()
    if any(k in texto for k in ["anime", "animacion", "animación", "naruto", "dragon ball", "one piece", "yu-gi-oh", "shinchan", "shin-chan", "conan"]):
        return "Anime y Animación"
    if any(k in texto for k in ["kids", "infantil", "junior", "jr", "cartoon", "peque", "baby", "pocoyo", "pocoyó", "plim plim", "bob esponja", "rugrats", "arnold"]):
        return "Infantiles"
    if any(k in texto for k in ["sport", "deporte", "futbol", "fútbol", "liga", "ufc", "mma", "poker", "motor", "rally", "tennis", "billiards", "golf", "fifa"]):
        return "Deportes"
    if any(k in texto for k in ["novela", "telenovela", "corazon", "corazón", "pasiones"]):
        return "Novelas"
    if any(k in texto for k in ["serie", "csi", "ncis", "macgyver", "walking dead", "star trek", "icarly", "kenan"]):
        return "Series"
    if any(k in texto for k in ["cine", "movie", "pelicula", "película", "film", "cinema", "terror", "horror", "western", "accion", "acción", "thriller"]):
        return "Cine y Películas"
    if any(k in texto for k in ["music", "música", "musica", "fm", "radio", "hits", "vevo", "kpop", "k-pop", "salsa", "cumbia", "vallenato", "rock", "concert", "estéreo", "estereo"]):
        return "Música"
    if any(k in texto for k in ["news", "noticia", "informativo", "24h", "24/7", "actualidad", "parlamento", "congreso", "senado"]):
        return "Noticias"
    if any(k in texto for k in ["relig", "cristo", "dios", "jesus", "jesús", "iglesia", "fe", "ewtn", "enlace", "bethel", "esne", "maria", "maría", "evang", "avivamiento", "bendicion", "bendición"]):
        return "Religiosos"
    if any(k in texto for k in ["docu", "cultura", "historia", "nature", "naturaleza", "ciencia", "science", "educa", "travel", "viajes", "cocina", "gastronomia", "estilo de vida", "fashion"]):
        return "Documentales y Cultura"
    if any(k in texto for k in ["comedia", "humor", "comedy", "entretenimiento", "entertainment", "variedades", "reality", "show"]):
        return "Entretenimiento y Variedades"
    return "General"

def es_radio(nombre_limpio, grupo_orig):
    texto = f"{nombre_limpio} {grupo_orig}".lower()
    return bool(re.search(r'\b(?:radio|fm|am|estéreo|estereo|rne|onda|cadena 103|top 102|top 107)\b', texto))

def es_regional_o_publico(nombre_limpio, grupo_orig, pais):
    texto = f"{nombre_limpio} {grupo_orig}".lower()
    if pais in REGIONES_LOCALES:
        for reg in REGIONES_LOCALES[pais]:
            if re.search(rf'\b{re.escape(reg)}\b', texto):
                return True
    palabras_reg = ["regional", "municipal", "local", "universidad", "educa", "asamblea", "legislativa", "congreso", "parlamento", "canal 7", "canal 8", "canal 9", "canal 10", "canal 11", "canal 12", "canal 13", "canal 14", "canal 21", "canal 24", "canal 26", "canal 33", "canal 44", "canal 56", "canal 79", "provincial", "ayuntamiento", "diputados"]
    return any(p in texto for p in palabras_reg)

def descargar_y_parsear():
    canales_raw = []
    for url in URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                lineas = resp.read().decode("utf-8", errors="ignore").splitlines()
            extinf = None
            headers = []
            for linea in lineas:
                linea = linea.strip()
                if not linea or linea.startswith("#EXTM3U"):
                    continue
                if linea.startswith("#EXTINF:"):
                    extinf = linea
                    headers = []
                elif linea.startswith("#EXTVLCOPT:") or linea.startswith("#KODIPROP:"):
                    headers.append(linea)
                elif not linea.startswith("#") and extinf:
                    canales_raw.append((extinf, headers, linea))
                    extinf = None
                    headers = []
        except Exception as e:
            print(f"Error descargando {url}: {e}")
    return canales_raw
def procesar_todo():
    raw = descargar_y_parsear()
    por_url = {}
    for extinf, headers, url in raw:
        if url not in por_url:
            por_url[url] = (extinf, headers, url)

    candidatos = {}
    for extinf, headers, url in por_url.values():
        tvg_id_m = re.search(r'tvg-id="([^"]*)"', extinf)
        tvg_logo_m = re.search(r'tvg-logo="([^"]*)"', extinf)
        group_m = re.search(r'group-title="([^"]*)"', extinf)
        nombre_orig = extinf.split(",")[-1].strip()

        tvg_id_limpio = limpiar_tvg_id(tvg_id_m.group(1) if tvg_id_m else "")
        tvg_logo = tvg_logo_m.group(1) if tvg_logo_m else ""
        grupo_orig = group_m.group(1) if group_m else ""
        nombre_limpio = limpiar_nombre(nombre_orig)

        clave_dedup = tvg_id_limpio.lower() if tvg_id_limpio else re.sub(r'[^a-z0-9]', '', nombre_limpio.lower())
        if not clave_dedup:
            clave_dedup = url

        calidad = calcular_calidad(url, headers)
        item = {
            "tvg_id": tvg_id_limpio,
            "tvg_logo": tvg_logo,
            "nombre": nombre_limpio,
            "grupo_orig": grupo_orig,
            "headers": headers,
            "url": url,
            "calidad": calidad
        }
        if clave_dedup not in candidatos or calidad > candidatos[clave_dedup]["calidad"]:
            candidatos[clave_dedup] = item

    grupos = defaultdict(list)
    for item in candidatos.values():
        marca = detectar_marca(item["nombre"], item["tvg_id"], item["url"], item["grupo_orig"])
        if marca:
            grupos[f"MARCA|{marca}"].append(item)
            continue

        pais = detectar_pais(item["tvg_id"], item["nombre"], item["grupo_orig"])
        if pais:
            if es_radio(item["nombre"], item["grupo_orig"]):
                grupos[f"PAIS|{pais} Radios"].append(item)
            elif es_regional_o_publico(item["nombre"], item["grupo_orig"], pais):
                grupos[f"PAIS|{pais} Regionales"].append(item)
            else:
                grupos[f"PAIS|{pais}"].append(item)
            continue

        tema = detectar_tematica(item["nombre"], item["grupo_orig"])
        grupos[f"TEMA|{tema}"].append(item)

    # Consolidación de grupos menores a 10 canales
    grupos_finales = defaultdict(list)
    latam_pequenos = ["Uruguay", "Panamá", "Nicaragua", "Cuba", "Puerto Rico", "Honduras", "Guatemala", "El Salvador", "Costa Rica", "Paraguay", "Bolivia", "República Dominicana"]

    for clave, lista in grupos.items():
        tipo, nombre_g = clave.split("|", 1)
        if nombre_g in ["Ecuador", "Ecuador Regionales", "Ecuador Radios"]:
            grupos_finales[clave].extend(lista)
        elif len(lista) >= 10:
            grupos_finales[clave].extend(lista)
        else:
            if tipo == "PAIS":
                if "Radios" in nombre_g:
                    grupos_finales["PAIS|Radios Internacionales"].extend(lista)
                elif any(p in nombre_g for p in latam_pequenos):
                    grupos_finales["PAIS|Centroamérica y Caribe"].extend(lista)
                else:
                    grupos_finales["PAIS|Internacional (Otros Países)"].extend(lista)
            elif tipo == "MARCA":
                grupos_finales["MARCA|Marcas y Plataformas FAST"].extend(lista)
            else:
                grupos_finales["TEMA|General"].extend(lista)

    # Construcción ordenada en 4 bloques
    orden_salida = []
    for g_ec in ["PAIS|Ecuador", "PAIS|Ecuador Regionales", "PAIS|Ecuador Radios"]:
        if g_ec in grupos_finales and grupos_finales[g_ec]:
            orden_salida.append((g_ec.split("|")[1], grupos_finales.pop(g_ec)))

    paises_ord = sorted([k for k in grupos_finales if k.startswith("PAIS|")])
    for k in paises_ord:
        orden_salida.append((k.split("|")[1], grupos_finales.pop(k)))

    marcas_ord = sorted([k for k in grupos_finales if k.startswith("MARCA|")])
    for k in marcas_ord:
        orden_salida.append((k.split("|")[1], grupos_finales.pop(k)))

    temas_ord = sorted([k for k in grupos_finales if k.startswith("TEMA|") and k != "TEMA|General"])
    for k in temas_ord:
        orden_salida.append((k.split("|")[1], grupos_finales.pop(k)))

    if "TEMA|General" in grupos_finales:
        orden_salida.append(("General", grupos_finales.pop("TEMA|General")))

    # Límite máximo de 100 grupos
    if len(orden_salida) > 100:
        excedentes = orden_salida[99:]
        orden_salida = orden_salida[:99]
        bolsa_general = []
        for _, items in excedentes:
            bolsa_general.extend(items)
        orden_salida.append(("General", bolsa_general))

    with open("senales_unificadas_latam.m3u", "w", encoding="utf-8") as f:
        f.write(EPG_HEADER + "\n\n")
        for nombre_grupo, canales in orden_salida:
            for c in sorted(canales, key=lambda x: x["nombre"].lower()):
                f.write(f'#EXTINF:-1 tvg-id="{c["tvg_id"]}" tvg-logo="{c["tvg_logo"]}" group-title="{nombre_grupo}",{c["nombre"]}\n')
                for h in c["headers"]:
                    f.write(h + "\n")
                f.write(c["url"] + "\n\n")

if __name__ == "__main__":
    procesar_todo()
