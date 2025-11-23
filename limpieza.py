import re
import pandas as pd
import numpy as np

# Intentar importar gender_guesser (opcional)
try:
    import gender_guesser.detector as gender
    _GENDER_AVAILABLE = True
    _gender_detector = gender.Detector(case_sensitive=False)
except Exception:
    _GENDER_AVAILABLE = False
    _gender_detector = None


# -------------------------
# FUNCIONES AUXILIARES
# -------------------------

def parse_marca_valor(valor):
    if pd.isna(valor):
        return pd.NaT

    s = str(valor).strip()

    if re.match(r"^\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2}:\d{2}$", s):
        return pd.to_datetime(s, format="%d/%m/%Y %H:%M:%S", errors="coerce")

    if re.match(r"^\d{4}-\d{2}-\d{2}T", s):
        return pd.to_datetime(s, errors="coerce")

    if re.match(r"^\d{4}-\d{2}-\d{2}\s+\d{1,2}:\d{2}:\d{2}$", s):
        return pd.to_datetime(s, errors="coerce")

    if re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", s):
        return pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")

    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return pd.to_datetime(s, errors="coerce")

    return pd.to_datetime(s, errors="coerce")


def has_time_in_string(s):
    if pd.isna(s):
        return False
    s = str(s)
    if re.search(r"\d{1,2}:\d{2}:\d{2}", s):
        return True
    if "T" in s and re.match(r"^\d{4}-\d{2}-\d{2}T", s):
        return True
    return False


def clean_phone(x):
    s = str(x).strip()
    if s.lower() in ["nan", "none", "", "0", "desconocido"]:
        return "Desconocido"

    s = re.sub(r'^[Pp]\s*:\s*', "", s).strip()
    s = re.sub(r"[^0-9+]", "", s)

    if s == "":
        return "Desconocido"

    if s.startswith("+") and not s.startswith("+593"):
        return s

    if s.startswith("+593"):
        digits = re.sub(r"[^0-9]", "", s)[3:]
        digits = digits[-9:] if len(digits) >= 9 else digits
        return "+593" + digits

    if s.startswith("593"):
        digits = s[3:]
        digits = digits[-9:] if len(digits) >= 9 else digits
        return "+593" + digits

    if s.startswith("0") and len(s) >= 10:
        digits = s[1:]
        digits = digits[-9:] if len(digits) >= 9 else digits
        return "+593" + digits

    if len(s) == 9 and s.startswith("9"):
        return "+593" + s

    if len(s) > 9:
        return "+593" + s[-9:]

    return "Desconocido"


# -------------------------
# CLASIFICACIÓN GEO
# -------------------------

clasificacion_geografica = {
    'PAISES': {
        'COLOMBIA', 'PERU', 'PERÚ', 'ESPAÑA', 'VENEZUELA', 'ARGENTINA',
        'CHILE', 'MEXICO', 'MÉXICO', 'USA', 'ESTADOS UNIDOS', 'BRASIL',
        'BOLIVIA', 'PARAGUAY', 'URUGUAY','ECUADOR'
    },

    # PRINCIPALES CIUDADES DE ECUADOR (todas las capitales provinciales + ciudades importantes)
    'CIUDADES': {
        'LOJA': ['LOJA', 'CIUDAD DE LOJA'],
        'QUITO': ['QUITO', 'SAN FRANCISCO DE QUITO'],
        'GUAYAQUIL': ['GUAYAQUIL', 'SANTIAGO DE GUAYAQUIL'],
        'CUENCA': ['CUENCA', 'SANTA ANA DE LOS RIOS DE CUENCA'],
        'AMBATO': ['AMBATO'],
        'MANTA': ['MANTA'],
        'MACHALA': ['MACHALA'],
        'IBARRA': ['IBARRA', 'SAN MIGUEL DE IBARRA'],
        'PORTOVIEJO': ['PORTOVIEJO'],
        'RIOBAMBA': ['RIOBAMBA'],
        'ESMERALDAS': ['ESMERALDAS'],
        'TULCAN': ['TULCAN', 'TULCÁN'],
        'BABAHOYO': ['BABAHOYO'],
        'LATACUNGA': ['LATACUNGA'],
        'SANTO DOMINGO': ['SANTO DOMINGO', 'SANTO DOMINGO DE LOS TSACHILAS'],
        'PUYO': ['PUYO'],
        'TENA': ['TENA'],
        'NUEVA LOJA': ['NUEVA LOJA', 'LAGO AGRIO'],
        'ZAMORA': ['ZAMORA'],
        'SALINAS': ['SALINAS'],
        'OTAVALO': ['OTAVALO'],
        'NARANJITO': ['NARANJITO'],
        'MILAGRO': ['MILAGRO'],
        'DURAN': ['DURAN', 'DURÁN'],
        'DAULE': ['DAULE'],
        'QUEVEDO': ['QUEVEDO'],
        'SANTA ELENA': ['SANTA ELENA'],
        'LA LIBERTAD': ['LA LIBERTAD']
    },

    # CANTONES POR PROVINCIA
    'CANTONES': {
        # PROVINCIA DE LOJA
        'CATAMAYO': ['CATAMAYO'],
        'CARIAMANGA': ['CARIAMANGA'],
        'CATACOCHA': ['CATACOCHA'],
        'MACARÁ': ['MACARA', 'MACARÁ'],
        'CELICA': ['CELICA'],
        'PINDAL': ['PINDAL'],
        'ZAPOTILLO': ['ZAPOTILLO'],
        'PUYANGO': ['PUYANGO'],
        'ALAMOR': ['ALAMOR'],
        'GONZANAMÁ': ['GONZANAMA', 'GONZANAMÁ'],
        'QUILANGA': ['QUILANGA'],
        'CALVAS': ['CALVAS'],
        'ESPÍNDOLA': ['ESPINDOLA', 'ESPÍNDOLA'],
        'SOZORANGA': ['SOZORANGA'],
        'CHAGUARPAMBA': ['CHAGUARPAMBA'],
        'OLMEDO': ['OLMEDO'],
        'PALTAS': ['PALTAS'],
        'SARAGURO': ['SARAGURO'],

        # PROVINCIA DE ZAMORA CHINCHIPE
        'EL PANGUI': ['EL PANGUI', 'PANGUI'],
        'YANTZAZA': ['YANTZAZA', 'YANZATZA'],
        'CENTINELA DEL CÓNDOR': ['CENTINELA DEL CONDOR', 'CENTINELA DEL CÓNDOR'],
        'CHINCHIPE': ['CHINCHIPE'],
        'NANGARITZA': ['NANGARITZA'],
        'PALANDA': ['PALANDA'],
        'PAQUISHA': ['PAQUISHA'],

        # PROVINCIA DE EL ORO
        'ZARUMA': ['ZARUMA'],
        'PIÑAS': ['PINAS', 'PIÑAS'],
        'PORTOVELO': ['PORTOVELO'],
        'ARENILLAS': ['ARENILLAS'],
        'HUAQUILLAS': ['HUAQUILLAS'],
        'PASAJE': ['PASAJE'],
        'SANTA ROSA': ['SANTA ROSA'],
        'EL GUABO': ['EL GUABO', 'GUABO'],
        'BALSAS': ['BALSAS'],
        'CHILLA': ['CHILLA'],
        'MARCABELÍ': ['MARCABELI', 'MARCABELÍ'],
        'ATAHUALPA': ['ATAHUALPA'],
        'LAS LAJAS': ['LAS LAJAS'],

        # PROVINCIA DE AZUAY
        'GUALACEO': ['GUALACEO'],
        'PAUTE': ['PAUTE'],
        'SIGSIG': ['SIGSIG'],
        'SANTA ISABEL': ['SANTA ISABEL'],
        'NABÓN': ['NABON', 'NABÓN'],
        'OÑA': ['ONA', 'OÑA'],
        'GIRÓN': ['GIRON', 'GIRÓN'],
        'PUCARÁ': ['PUCARA', 'PUCARÁ'],
        'SAN FERNANDO': ['SAN FERNANDO'],
        'CHORDELEG': ['CHORDELEG'],
        'EL PAN': ['EL PAN'],
        'SEVILLA DE ORO': ['SEVILLA DE ORO'],
        'GUACHAPALA': ['GUACHAPALA'],
        'CAMILO PONCE ENRÍQUEZ': ['CAMILO PONCE ENRIQUEZ', 'CAMILO PONCE ENRÍQUEZ'],

        # PROVINCIA DE PICHINCHA
        'CAYAMBE': ['CAYAMBE'],
        'MEJÍA': ['MEJIA', 'MEJÍA'],
        'PEDRO MONCAYO': ['PEDRO MONCAYO'],
        'RUMIÑAHUI': ['RUMINAHUI', 'RUMIÑAHUI'],
        'SAN MIGUEL DE LOS BANCOS': ['SAN MIGUEL DE LOS BANCOS'],
        'PEDRO VICENTE MALDONADO': ['PEDRO VICENTE MALDONADO'],
        'PUERTO QUITO': ['PUERTO QUITO'],

        # PROVINCIA DE TUNGURAHUA
        'BAÑOS': ['BANOS', 'BAÑOS', 'BANOS DE AGUA SANTA'],
        'CEVALLOS': ['CEVALLOS'],
        'MOCHA': ['MOCHA'],
        'PATATE': ['PATATE'],
        'PELILEO': ['PELILEO'],
        'PÍLLARO': ['PILLARO', 'PÍLLARO'],
        'QUERO': ['QUERO'],
        'TISALEO': ['TISALEO'],

        # PROVINCIA DE IMBABURA
        'COTACACHI': ['COTACACHI'],
        'ANTONIO ANTE': ['ANTONIO ANTE'],
        'PIMAMPIRO': ['PIMAMPIRO'],
        'URCUQUÍ': ['URCUQUI', 'URCUQUÍ'],

        # PROVINCIA DE CAÑAR
        'AZOGUES': ['AZOGUES'],
        'BIBLIÁN': ['BIBLIAN', 'BIBLIÁN'],
        'CAÑAR': ['CANAR', 'CAÑAR'],
        'LA TRONCAL': ['LA TRONCAL'],
        'DELEG': ['DELEG'],
        'SUSCAL': ['SUSCAL'],
        'EL TAMBO': ['EL TAMBO'],

        # PROVINCIA DE MANABÍ
        'JIPIJAPA': ['JIPIJAPA'],
        'MONTECRISTI': ['MONTECRISTI'],
        'CHONE': ['CHONE'],
        'EL CARMEN': ['EL CARMEN'],
        'PEDERNALES': ['PEDERNALES'],
        'BAHÍA DE CARÁQUEZ': ['BAHIA DE CARAQUEZ', 'BAHÍA DE CARÁQUEZ', 'BAHIA'],
        'CALCETA': ['CALCETA'],
        'TOSAGUA': ['TOSAGUA'],
        'SUCRE': ['SUCRE'],
        'ROCAFUERTE': ['ROCAFUERTE'],

        # PROVINCIA DE LOS RÍOS
        'VENTANAS': ['VENTANAS'],
        'VINCES': ['VINCES'],
        'BABA': ['BABA'],
        'MONTALVO': ['MONTALVO'],
        'PALENQUE': ['PALENQUE'],
        'PUEBLO VIEJO': ['PUEBLO VIEJO'],
        'URDANETA': ['URDANETA'],
        'BUENA FE': ['BUENA FE'],
        'VALENCIA': ['VALENCIA'],
        'MOCACHE': ['MOCACHE'],

        # PROVINCIA DE GUAYAS
        'ALFREDO BAQUERIZO MORENO': ['ALFREDO BAQUERIZO MORENO'],
        'BALAO': ['BALAO'],
        'BALZAR': ['BALZAR'],
        'COLIMES': ['COLIMES'],
        'CORONEL MARCELINO MARIDUEÑA': ['CORONEL MARCELINO MARIDUENA'],
        'EL EMPALME': ['EL EMPALME', 'EMPALME'],
        'EL TRIUNFO': ['EL TRIUNFO'],
        'GENERAL ANTONIO ELIZALDE': ['GENERAL ANTONIO ELIZALDE'],
        'ISIDRO AYORA': ['ISIDRO AYORA'],
        'LOMAS DE SARGENTILLO': ['LOMAS DE SARGENTILLO'],
        'MARCELINO MARIDUEÑA': ['MARCELINO MARIDUENA'],
        'NARANJAL': ['NARANJAL'],
        'NOBOL': ['NOBOL'],
        'PALESTINA': ['PALESTINA'],
        'PEDRO CARBO': ['PEDRO CARBO'],
        'PLAYAS': ['PLAYAS'],
        'SALITRE': ['SALITRE'],
        'SAMBORONDÓN': ['SAMBORONDON', 'SAMBORONDÓN'],
        'SANTA LUCÍA': ['SANTA LUCIA', 'SANTA LUCÍA'],
        'SIMÓN BOLÍVAR': ['SIMON BOLIVAR', 'SIMÓN BOLÍVAR'],
        'YAGUACHI': ['YAGUACHI'],

        # PROVINCIA DE CHIMBORAZO
        'ALAUSÍ': ['ALAUSI', 'ALAUSÍ'],
        'COLTA': ['COLTA'],
        'CHAMBO': ['CHAMBO'],
        'CHUNCHI': ['CHUNCHI'],
        'GUAMOTE': ['GUAMOTE'],
        'GUANO': ['GUANO'],
        'PALLATANGA': ['PALLATANGA'],
        'PENIPE': ['PENIPE'],
        'CUMANDÁ': ['CUMANDA', 'CUMANDÁ'],

        # PROVINCIA DE COTOPAXI
        'LATACUNGA': ['LATACUNGA'],
        'LA MANÁ': ['LA MANA', 'LA MANÁ'],
        'PANGUA': ['PANGUA'],
        'PUJILÍ': ['PUJILI', 'PUJILÍ'],
        'SALCEDO': ['SALCEDO'],
        'SAQUISILÍ': ['SAQUISILI', 'SAQUISILÍ'],
        'SIGCHOS': ['SIGCHOS'],
        'EL CORAZON' : ['PANGUA'],

        # PROVINCIA DE MORONA SANTIAGO
        'GUALAQUIZA': ['GUALAQUIZA'],
        'LIMÓN INDANZA': ['LIMON INDANZA', 'LIMÓN INDANZA'],
        'PALORA': ['PALORA'],
        'SANTIAGO': ['SANTIAGO'],
        'SUCÚA': ['SUCUA', 'SUCÚA'],
        'HUAMBOYA': ['HUAMBOYA'],
        'SAN JUAN BOSCO': ['SAN JUAN BOSCO'],
        'TAISHA': ['TAISHA'],
        'LOGROÑO': ['LOGRONO', 'LOGROÑO'],
        'PABLO SEXTO': ['PABLO SEXTO'],
        'TIWINTZA': ['TIWINTZA'],

        # PROVINCIA DE PASTAZA
        'MERA': ['MERA'],
        'SANTA CLARA': ['SANTA CLARA'],
        'ARAJUNO': ['ARAJUNO'],

        # PROVINCIA DE NAPO
        'ARCHIDONA': ['ARCHIDONA'],
        'EL CHACO': ['EL CHACO'],
        'QUIJOS': ['QUIJOS'],
        'CARLOS JULIO AROSEMENA TOLA': ['CARLOS JULIO AROSEMENA TOLA'],

        # PROVINCIA DE ORELLANA
        'FRANCISCO DE ORELLANA': ['FRANCISCO DE ORELLANA'],
        'AGUARICO': ['AGUARICO'],
        'LA JOYA DE LOS SACHAS': ['LA JOYA DE LOS SACHAS'],
        'LORETO': ['LORETO'],

        # PROVINCIA DE SUCUMBÍOS
        'GONZALO PIZARRO': ['GONZALO PIZARRO'],
        'PUTUMAYO': ['PUTUMAYO'],
        'SHUSHUFINDI': ['SHUSHUFINDI'],
        'SUCUMBÍOS': ['SUCUMBIOS', 'SUCUMBÍOS'],
        'CASCALES': ['CASCALES'],
        'CUYABENO': ['CUYABENO'],

        # PROVINCIA DE CARCHI
        'MONTÚFAR': ['MONTUFAR', 'MONTÚFAR'],
        'BOLÍVAR': ['BOLIVAR', 'BOLÍVAR'],
        'ESPEJO': ['ESPEJO'],
        'MIRA': ['MIRA'],
        'SAN PEDRO DE HUACA': ['SAN PEDRO DE HUACA'],

        # PROVINCIA DE ESMERALDAS
        'ATACAMES': ['ATACAMES'],
        'ELOY ALFARO': ['ELOY ALFARO'],
        'MUISNE': ['MUISNE'],
        'QUININDÉ': ['QUININDE', 'QUININDÉ'],
        'SAN LORENZO': ['SAN LORENZO'],
        'RIOVERDE': ['RIOVERDE'],

        # PROVINCIA DE SANTA ELENA
        'SANTA ELENA': ['SANTA ELENA'],
        'LA LIBERTAD': ['LA LIBERTAD'],

        # PROVINCIA DE GALÁPAGOS
        'SAN CRISTÓBAL': ['SAN CRISTOBAL', 'SAN CRISTÓBAL'],
        'ISABELA': ['ISABELA'],
        'SANTA CRUZ': ['SANTA CRUZ']
    },

    # PARROQUIAS IMPORTANTES (principalmente de Loja y ciudades grandes)
    'PARROQUIAS': {
        # Parroquias urbanas de Loja ciudad
        'EL VALLE': ['EL VALLE', 'VALLE'],
        'SUCRE': ['SUCRE'],
        'SAN SEBASTIÁN': ['SAN SEBASTIAN', 'SAN SEBASTIÁN'],
        'EL SAGRARIO': ['EL SAGRARIO', 'SAGRARIO'],

        # Parroquias rurales de Loja
        'MALACATOS': ['MALACATOS'],
        'VILCABAMBA': ['VILCABAMBA'],
        'YANGANA': ['YANGANA'],
        'QUINARA': ['QUINARA'],
        'SAN LUCAS': ['SAN LUCAS'],
        'SANTIAGO': ['SANTIAGO'],
        'CHANTACO': ['CHANTACO'],
        'CHUQUIRIBAMBA': ['CHUQUIRIBAMBA'],
        'EL CISNE': ['EL CISNE', 'CISNE'],
        'GUALEL': ['GUALEL'],
        'JIMBILLA': ['JIMBILLA'],
        'TAQUIL': ['TAQUIL'],
        'SAN PEDRO DE LA BENDITA': ['SAN PEDRO DE LA BENDITA', 'LA BENDITA'],

        # Parroquias de Catamayo
        'LA TOMA': ['LA TOMA'],
        'EL TAMBO': ['EL TAMBO', 'TAMBO'],
        'ZAMBI': ['ZAMBI', 'ZUMBI'],
        'GUAYQUICHUMA': ['GUAYQUICHUMA'],

        # Parroquias de otros cantones de Loja
        'CARIGÁN': ['CARIGAN', 'CARIGÁN'],
        'NAMBACOLA': ['NAMBACOLA'],
        'CHUQUIRIBAMBA': ['CHUQUIRIBAMBA'],
        'EL LUCERO': ['EL LUCERO'],
        'LARAMA': ['LARAMA'],
        'SABIANGO': ['SABIANGO'],
        'UTUANA': ['UTUANA'],
        'SAN PABLO DE TENTA': ['SAN PABLO DE TENTA', 'SAN PABLO'],
        'EL AIRO': ['EL AIRO'],
        'EL INGENIO': ['EL INGENIO'],
        'JIMBURA': ['JIMBURA'],
        'COLAISACA': ['COLAISACA'],
        'EL LIMO': ['EL LIMO'],
        'SAN ANTONIO DE LAS ARADAS': ['SAN ANTONIO DE LAS ARADAS'],

        # Parroquias importantes de otras provincias
        'CUMBAYÁ': ['CUMBAYA', 'CUMBAYÁ'],
        'TUMBACO': ['TUMBACO'],
        'CONOCOTO': ['CONOCOTO'],
        'POMASQUI': ['POMASQUI'],
        'CALDERÓN': ['CALDERON', 'CALDERÓN'],
        'SANGOLQUÍ': ['SANGOLQUI', 'SANGOLQUÍ'],
        'TURI': ['TURI'],
        'SININCAY': ['SININCAY'],
        'RICAURTE': ['RICAURTE'],
        'BAÑOS': ['BANOS', 'BAÑOS'],
        'TURI': ['TURI'],
        'GUALACEO': ['GUALACEO'],
        'CHORDELEG': ['CHORDELEG']
    }
}


def normalizar_texto_basico(s):
    if pd.isna(s):
        return ""
    s = str(s).strip().upper()
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s


def clasificar_ubicacion(u):
    u = normalizar_texto_basico(u)
    if u == "" or u == "DESCONOCIDO":
        return ("DESCONOCIDO", "DESCONOCIDO")

    if u in clasificacion_geografica['PAISES']:
        return ("PAIS", u)

    for ciudad, variantes in clasificacion_geografica['CIUDADES'].items():
        if u == ciudad or u in variantes:
            return ("CIUDAD", ciudad)

    for canton, variantes in clasificacion_geografica['CANTONES'].items():
        if u == canton or u in variantes:
            return ("CANTON", canton)

    for parroquia, variantes in clasificacion_geografica['PARROQUIAS'].items():
        if u == parroquia or u in variantes:
            return ("PARROQUIA", parroquia)

    return ("OTRO", u)


# -------------------------
# GÉNERO
# -------------------------

def obtener_primer_nombre_crudo(nombre_completo):
    if pd.isna(nombre_completo):
        return ""
    s = normalizar_texto_basico(nombre_completo)
    prefijos = {"LIC", "DR", "ING", "SRA", "SRA.", "SR", "SR."}
    tokens = [t for t in s.split() if t not in prefijos and len(t) > 1]
    return tokens[0] if tokens else ""


def inferir_genero_combined(nombre_completo):
    primer = obtener_primer_nombre_crudo(nombre_completo)
    if primer == "":
        return "DESCONOCIDO"

    if _GENDER_AVAILABLE and _gender_detector is not None:
        r = _gender_detector.get_gender(primer)
        mapg = {'male': 'HOMBRE', 'mostly_male': 'HOMBRE',
                'female': 'MUJER', 'mostly_female': 'MUJER'}
        if r in mapg:
            return mapg[r]

    if primer.endswith("A"):
        return "MUJER"
    if primer.endswith("O"):
        return "HOMBRE"
    if primer[-1] in {"I", "Y"}:
        return "MUJER"

    return "DESCONOCIDO"


# -------------------------
# FUNCIÓN PRINCIPAL
# -------------------------

def limpiar_dataset(path):

    df = pd.read_excel(path, header=0, dtype=object)

    # ---- DETECTAR ASESOR ----
    col_asesor = None
    for c in df.columns:
        if "asesor" in str(c).lower():
            col_asesor = c
            break

    if col_asesor is None:
        df["Asesor"] = "DESCONOCIDO"
    else:
        df["Asesor"] = (
            df[col_asesor]
            .astype(str)
            .str.strip()
            .str.upper()
            .replace({"": "DESCONOCIDO", "nan": "DESCONOCIDO"})
        )

    # ---- MARCA TEMPORAL ----

    posibles = ["marca temporal", "marca_temporal", "marca-temporal", "timestamp", "marca"]
    columna_marca = None

    for col in df.columns:
        if any(p in str(col).lower() for p in posibles):
            columna_marca = col
            break

    if columna_marca is None:
        df["__marca_raw"] = np.nan
        df["Marca temporal"] = pd.NaT
    else:
        df["__marca_raw"] = df[columna_marca].astype(str)
        df["Marca temporal"] = df[columna_marca].apply(parse_marca_valor)

    # ---- EXTRAER HORA ----

    def obtener_hora(row):
        marca = row["Marca temporal"]
        raw = row["__marca_raw"]
        if pd.isna(marca):
            return "desconocido"
        if has_time_in_string(raw):
            return int(marca.hour)
        return "desconocido"

    df["hora"] = df.apply(obtener_hora, axis=1)

    # ---- DUPLICADOS ----

    subset_dup = []
    if "Teléfono:" in df.columns:
        subset_dup.append("Teléfono:")
    if "Dirección de correo electrónico" in df.columns:
        subset_dup.append("Dirección de correo electrónico")

    df["es_duplicado"] = (
        df.duplicated(subset=subset_dup, keep=False).astype(int) if subset_dup else 0
    )

    # ---- CIUDADES ----

    if "Ciudad:" in df.columns:
        df["Ciudad:"] = df["Ciudad:"].astype(str).apply(
            lambda x: normalizar_texto_basico(x) if x and x != "nan" else "DESCONOCIDO"
        )
        df[["nivel_geografico", "ubicacion_normalizada"]] = df["Ciudad:"].apply(
            lambda x: pd.Series(clasificar_ubicacion(x))
        )
    else:
        df["Ciudad:"] = "DESCONOCIDO"
        df["nivel_geografico"] = "DESCONOCIDO"
        df["ubicacion_normalizada"] = "DESCONOCIDO"

    # ---- TELÉFONO ----

    if "Teléfono:" in df.columns:
        df["Teléfono:"] = df["Teléfono:"].apply(clean_phone)
    else:
        df["Teléfono:"] = "Desconocido"

    # ---- CORREO ----

    col_correo = "Dirección de correo electrónico"
    if col_correo in df.columns:
        df[col_correo] = (
            df[col_correo]
            .astype(str)
            .str.strip()
            .str.lower()
            .replace({"nan": "desconocido", "": "desconocido", "none": "desconocido"})
        )
    else:
        df[col_correo] = "desconocido"

    # ---- NOMBRES ----

    nombres_col = None
    if "Nombres:" in df.columns:
        nombres_col = "Nombres:"
    elif "Nombres" in df.columns:
        nombres_col = "Nombres"

    apellidos_col = None
    if "Apellidos:" in df.columns:
        apellidos_col = "Apellidos:"
    elif "Apellidos" in df.columns:
        apellidos_col = "Apellidos"

    if nombres_col and apellidos_col:
        df["Nombres_completos"] = (
            df[nombres_col].astype(str).str.strip()
            + " "
            + df[apellidos_col].astype(str).str.strip()
        )
    elif nombres_col:
        df["Nombres_completos"] = df[nombres_col].astype(str).str.strip()
    else:
        df["Nombres_completos"] = "DESCONOCIDO"

    # ---- CATEGORÍAS ----

    for col in ["Medio de contacto", "Seleccione la maestría de su interés", "Requeriemiento"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()

    # ---- GÉNERO ----

    df["GENERO"] = df["Nombres_completos"].apply(inferir_genero_combined)

    # ---------------------------------------------
    #  USAR LA COLUMNA "FECHA" PARA LAS FECHAS
    # ---------------------------------------------

    # Buscar columna fecha
    posibles_fechas = ["fecha", "fecha:", "date", "día", "dia", "fecha registro", "fecha_registro"]
    col_fecha = None

    for col in df.columns:
        if any(p in str(col).lower() for p in posibles_fechas):
            col_fecha = col
            break

    # Si no existe, crear una columna fecha vacía
    if col_fecha is None:
        df["Fecha"] = pd.NaT
    else:
        df["Fecha"] = pd.to_datetime(df[col_fecha], errors="coerce")

    # ------------------------------
    # EXTRAER CAMPOS DE LA FECHA
    # ------------------------------

    if df["Fecha"].notna().sum() > 0:

        # Año
        df["anio"] = df["Fecha"].dt.year.fillna("DESCONOCIDO")

        # Mes numérico
        df["mes"] = df["Fecha"].dt.month.fillna("DESCONOCIDO")

        # Día numérico
        df["dia"] = df["Fecha"].dt.day.fillna("DESCONOCIDO")

        # Día de semana
        dias_es = {
            "Monday": "Lunes",
            "Tuesday": "Martes",
            "Wednesday": "Miércoles",
            "Thursday": "Jueves",
            "Friday": "Viernes",
            "Saturday": "Sábado",
            "Sunday": "Domingo",
        }
        df["dia_semana"] = df["Fecha"].dt.day_name().map(dias_es)
        df["dia_semana"] = df["dia_semana"].fillna("DESCONOCIDO")

        # Nombre del mes
        meses_dict = {
            1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL", 5: "MAYO", 6: "JUNIO",
            7: "JULIO", 8: "AGOSTO", 9: "SEPTIEMBRE", 10: "OCTUBRE",
            11: "NOVIEMBRE", 12: "DICIEMBRE"
        }
        df["mes_nombre"] = df["mes"].map(meses_dict)
        df["mes_nombre"] = df["mes_nombre"].fillna("DESCONOCIDO")

    else:
        # Si TODAS las fechas son inválidas
        df["anio"] = "DESCONOCIDO"
        df["mes"] = "DESCONOCIDO"
        df["dia"] = "DESCONOCIDO"
        df["dia_semana"] = "DESCONOCIDO"
        df["mes_nombre"] = "DESCONOCIDO"

    # ---- DATAFRAME REDUCIDO ----

    cols_reducidas = [
        "Marca temporal",
        "hora",
        "Nombres_completos",
        "Dirección de correo electrónico",
        "Teléfono:",
        "Ciudad:",
        "ubicacion_normalizada",
        "nivel_geografico",
        "Seleccione la maestría de su interés",
        "Medio de contacto",
        "GENERO",
        "anio",
        "mes",
        "dia",
        "mes_nombre",
        "dia_semana",
        "es_duplicado",
        "Asesor",
    ]

    cols_reducidas = [c for c in cols_reducidas if c in df.columns]

    df_reducido = df[cols_reducidas].copy()
    df_reducido["hora"] = df_reducido["hora"].astype(object)
            
    # ---- GUARDAR ----

    outname = "datos_campaña_limpios.xlsx"
    # --- Quitar timezone de datetimes ---
    for col in df_reducido.columns:
        if pd.api.types.is_datetime64_any_dtype(df_reducido[col]):
            try:
                df_reducido[col] = df_reducido[col].dt.tz_localize(None)
            except:
                pass

    # --- Guardar sin errores ---
    try:
        df_reducido.to_excel(outname, index=False)
    except Exception:
        df_reducido = df_reducido.astype(str)
        df_reducido.to_excel(outname, index=False)

    return df_reducido

# PRUEBA MANUAL
if __name__ == "__main__":
    path = "/mnt/data/datos_campaña.xlsx"
    df_clean = limpiar_dataset(path)
    print(df_clean.head())
    print("Archivo generado: datos_campaña_limpios.xlsx")
