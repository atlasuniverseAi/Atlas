# ============================================================

# NÉMESIS AI — BUSCADOR DOCUMENTAL 3.0

# Arquitectura multi-proveedor

# ============================================================

import os

import re

import json

import logging

import urllib.request

import urllib.parse

from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger("NEMESIS.BUSCADOR_V3")

VERSION = "3.0.0"

class BuscadorDocumentalV3:

    def __init__(self):

        self.timeout = 15

        self.limite = 8

        self.openalex_key = os.getenv(

            "OPENALEX_API_KEY", ""

        )

        self.semantic_key = os.getenv(

            "SEMANTIC_SCHOLAR_API_KEY", ""

        )

    # ========================================================

    # CONEXIÓN HTTP

    # ========================================================

    def consultar_api(self, url, headers=None):

        cabeceras = {

            "User-Agent": "NemesisAI/3.0",

            "Accept": "application/json"

        }

        if headers:

            cabeceras.update(headers)

        peticion = urllib.request.Request(

            url,

            headers=cabeceras

        )

        with urllib.request.urlopen(

            peticion,

            timeout=self.timeout

        ) as respuesta:

            if respuesta.status != 200:

                raise RuntimeError(

                    f"HTTP {respuesta.status}"

                )

            return json.loads(

                respuesta.read().decode("utf-8")

            )

    # ========================================================

    # OPENALEX

    # ========================================================

    def buscar_openalex(self, pregunta):

        parametros = {

            "search": pregunta,

            "per-page": self.limite

        }

        if self.openalex_key:

            parametros["api_key"] = self.openalex_key

        url = (

            "https://api.openalex.org/works?"

            + urllib.parse.urlencode(parametros)

        )

        datos = self.consultar_api(url)

        resultados = []

        for item in datos.get("results", []):

            autores = []

            for autor in item.get("authorships", []):

                nombre = (

                    autor.get("author", {})

                    .get("display_name")

                )

                if nombre:

                    autores.append(nombre)

            resultados.append({

                "proveedor": "OpenAlex",

                "titulo": item.get("title"),

                "autores": autores,

                "fecha": item.get("publication_year"),

                "doi": item.get("doi"),

                "citas": item.get("cited_by_count", 0),

                "url": item.get("id")

            })

        return resultados

    # ========================================================

    # CROSSREF

    # ========================================================

    def buscar_crossref(self, pregunta):

        parametros = {

            "query.bibliographic": pregunta,

            "rows": self.limite

        }

        url = (

            "https://api.crossref.org/works?"

            + urllib.parse.urlencode(parametros)

        )

        datos = self.consultar_api(url)

        resultados = []

        elementos = (

            datos.get("message", {})

            .get("items", [])

        )

        for item in elementos:

            autores = []

            for autor in item.get("author", []):

                nombre = " ".join(

                    filter(

                        None,

                        [

                            autor.get("given"),

                            autor.get("family")

                        ]

                    )

                )

                if nombre:

                    autores.append(nombre)

            titulo = item.get("title", [""])

            resultados.append({

                "proveedor": "Crossref",

                "titulo": titulo[0] if titulo else "",

                "autores": autores,

                "fecha": item.get("created", {}).get("date-time"),

                "doi": item.get("DOI"),

                "citas": None,

                "url": item.get("URL")

            })

        return resultados

    # ========================================================

    # SEMANTIC SCHOLAR

    # ========================================================

    def buscar_semantic_scholar(self, pregunta):

        parametros = {

            "query": pregunta,

            "limit": self.limite,

            "fields": (

                "title,authors,year,abstract,"

                "url,citationCount,externalIds"

            )

        }

        url = (

            "https://api.semanticscholar.org/"

            "graph/v1/paper/search?"

            + urllib.parse.urlencode(parametros)

        )

        headers = {}

        if self.semantic_key:

            headers["x-api-key"] = self.semantic_key

        datos = self.consultar_api(

            url,

            headers

        )

        resultados = []

        for item in datos.get("data", []):

            autores = [

                autor.get("name")

                for autor in item.get("authors", [])

            ]

            externos = item.get(

                "externalIds", {}

            ) or {}

            resultados.append({

                "proveedor": "Semantic Scholar",

                "titulo": item.get("title"),

                "autores": autores,

                "fecha": item.get("year"),

                "doi": externos.get("DOI"),

                "citas": item.get("citationCount"),

                "url": item.get("url"),

                "resumen": item.get("abstract")

            })

        return resultados

    # ========================================================

    # ELIMINACIÓN DE DUPLICADOS

    # ========================================================

    def eliminar_duplicados(self, resultados):

        unicos = {}

        for item in resultados:

            doi = (

                item.get("doi") or ""

            ).lower().strip()

            titulo = re.sub(

                r"[^a-z0-9]+",

                " ",

                (item.get("titulo") or "").lower()

            ).strip()

            clave = doi or titulo

            if not clave:

                continue

            if clave not in unicos:

                item["procedencias"] = [

                    item["proveedor"]

                ]

                unicos[clave] = item

            else:

                actual = unicos[clave]

                if (

                    item["proveedor"]

                    not in actual["procedencias"]

                ):

                    actual["procedencias"].append(

                        item["proveedor"]

                    )

                if (

                    not actual.get("resumen")

                    and item.get("resumen")

                ):

                    actual["resumen"] = (

                        item["resumen"]

                    )

        return list(unicos.values())

    # ========================================================

    # EVALUADOR DE RELEVANCIA DOCUMENTAL

    # ========================================================

    def evaluar_relevancia(self, pregunta, documento):

        palabras_vacias = {

            "de", "la", "el", "los", "las", "un", "una",

            "unos", "unas", "y", "o", "en", "con", "por",

            "para", "del", "al", "que", "se", "su", "sus",

            "desde", "hasta", "entre", "sobre", "como",

            "actuales", "actual", "investiga",

            "investigacion", "relacion", "fundamentos",

            "cientificos"

        }

        def extraer_palabras(texto):

            texto = (texto or "").lower()

            return {

                palabra

                for palabra in re.findall(

                    r"[a-záéíóúüñ0-9]+",

                    texto

                )

                if len(palabra) > 2

                and palabra not in palabras_vacias

            }

        terminos = extraer_palabras(pregunta)

        titulo = extraer_palabras(

            documento.get("titulo")

        )

        resumen = extraer_palabras(

            documento.get("resumen")

        )

        if not terminos:

            return 0

        coincidencias_titulo = len(

            terminos & titulo

        )

        coincidencias_resumen = len(

            terminos & resumen

        )

        cobertura_titulo = (

            coincidencias_titulo / len(terminos)

        )

        cobertura_resumen = (

            coincidencias_resumen / len(terminos)

        )

        if resumen:

            puntuacion = (

                cobertura_titulo * 70

                + cobertura_resumen * 30

            )

        else:

            puntuacion = cobertura_titulo * 100

        return round(

            min(puntuacion, 100),

            2

        )

    # ========================================================

    # CLASIFICACIÓN DE RELEVANCIA

    # ========================================================

    def clasificar_relevancia(self, puntuacion):

        if puntuacion >= 50:

            return "relevante"

        if puntuacion >= 20:

            return "parcialmente relevante"

        return "irrelevante"

    # ========================================================

    # ORDENACIÓN DE RESULTADOS

    # ========================================================

    def ordenar_por_relevancia(

        self,

        pregunta,

        resultados

    ):

        for documento in resultados:

            puntuacion = self.evaluar_relevancia(

                pregunta,

                documento

            )

            documento["relevancia"] = puntuacion

            documento["clasificacion"] = (

                self.clasificar_relevancia(

                    puntuacion

                )

            )

        return sorted(

            resultados,

            key=lambda documento: documento["relevancia"],

            reverse=True

        )

    # ========================================================

    # MOTOR PRINCIPAL DE BÚSQUEDA

    # ========================================================

    def buscar(self, pregunta, fuentes=None):

        if not isinstance(pregunta, str):

            raise ValueError(

                "La pregunta debe ser texto."

            )

        pregunta = pregunta.strip()

        if len(pregunta) < 3:

            raise ValueError(

                "La pregunta es demasiado corta."

            )

        if len(pregunta) > 500:

            pregunta = pregunta[:500]

        proveedores = {

            "openalex": self.buscar_openalex,

            "crossref": self.buscar_crossref,

            "semantic_scholar": self.buscar_semantic_scholar

        }

        seleccionados = (

            [f.lower() for f in fuentes]

            if fuentes else list(proveedores)

        )

        if not seleccionados:

            seleccionados = list(proveedores)

        if len(set(seleccionados)) != len(seleccionados):

            raise ValueError(

                "Hay proveedores duplicados."

            )

        desconocidos = (

            set(seleccionados) - set(proveedores)

        )

        if desconocidos:

            raise ValueError(

                "Proveedores desconocidos: "

                + ", ".join(sorted(desconocidos))

            )

        resultados = []

        estados = {}

        with ThreadPoolExecutor(

            max_workers=len(seleccionados)

        ) as executor:

            tareas = {

                executor.submit(

                    proveedores[nombre],

                    pregunta

                ): nombre

                for nombre in seleccionados

            }

            for tarea in as_completed(tareas):

                nombre = tareas[tarea]

                try:

                    datos = tarea.result()

                    resultados.extend(datos)

                    estados[nombre] = {

                        "estado": "correcto",

                        "resultados": len(datos)

                    }

                except Exception as error:

                    logger.warning(

                        "Error en %s: %s",

                        nombre,

                        type(error).__name__

                    )

                    estados[nombre] = {

                        "estado": "error",

                        "error": str(error)[:150]

                    }

        # Primero eliminamos duplicados.

        resultados = self.eliminar_duplicados(

            resultados

        )

        # Después evaluamos y ordenamos la relevancia.

        resultados = self.ordenar_por_relevancia(

            pregunta,

            resultados

        )

        disponibles = sum(

            1

            for estado in estados.values()

            if estado["estado"] == "correcto"

        )

        if disponibles == len(seleccionados):

            estado_general = "correcto"

        elif disponibles > 0:

            estado_general = "parcial"

        else:

            estado_general = "sin_resultados"

        return {

            "sistema": "NÉMESIS AI",

            "motor": "BuscadorDocumentalV3",

            "version": VERSION,

            "consulta": pregunta,

            "estado": estado_general,

            "total": len(resultados),

            "proveedores": estados,

            "resultados": resultados,

            "nota": (

                "Los resultados documentales requieren "

                "verificación antes de considerarse "

                "evidencia científica."

            )

        }

# ============================================================

# FIN BUSCADOR DOCUMENTAL 3.0

# ============================================================# ============================================================

# NÉMESIS AI — BUSCADOR DOCUMENTAL 3.0

# Arquitectura multi-proveedor

# ============================================================

import os

import re

import json

import logging

import urllib.request

import urllib.parse

import urllib.error

from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger("NEMESIS.BUSCADOR_V3")

VERSION = "3.0.0"

class BuscadorDocumentalV3:

    def __init__(self):

        self.timeout = 15

        self.limite = 8

        self.openalex_key = os.getenv(

            "OPENALEX_API_KEY", ""

        )

        self.semantic_key = os.getenv(

            "SEMANTIC_SCHOLAR_API_KEY", ""

        )

    # ========================================================

    # CONEXIÓN HTTP

    # ========================================================

    def consultar_api(self, url, headers=None):

        cabeceras = {

            "User-Agent": "NemesisAI/3.0",

            "Accept": "application/json"

        }

        if headers:

            cabeceras.update(headers)

        peticion = urllib.request.Request(

            url,

            headers=cabeceras

        )

        with urllib.request.urlopen(

            peticion,

            timeout=self.timeout

        ) as respuesta:

            if respuesta.status != 200:

                raise RuntimeError(

                    f"HTTP {respuesta.status}"

                )

            return json.loads(

                respuesta.read().decode("utf-8")

            )

    # ========================================================

    # OPENALEX

    # ========================================================

    def buscar_openalex(self, pregunta):

        parametros = {

            "search": pregunta,

            "per-page": self.limite

        }

        if self.openalex_key:

            parametros["api_key"] = self.openalex_key

        url = (

            "https://api.openalex.org/works?"

            + urllib.parse.urlencode(parametros)

        )

        datos = self.consultar_api(url)

        resultados = []

        for item in datos.get("results", []):

            autores = []

            for autor in item.get("authorships", []):

                nombre = (

                    autor.get("author", {})

                    .get("display_name")

                )

                if nombre:

                    autores.append(nombre)

            resultados.append({

                "proveedor": "OpenAlex",

                "titulo": item.get("title"),

                "autores": autores,

                "fecha": item.get(

                    "publication_year"

                ),

                "doi": item.get("doi"),

                "citas": item.get(

                    "cited_by_count", 0

                ),

                "url": item.get("id")

            })

        return resultados

    # ========================================================

    # CROSSREF

    # ========================================================

    def buscar_crossref(self, pregunta):

        parametros = {

            "query.bibliographic": pregunta,

            "rows": self.limite

        }

        url = (

            "https://api.crossref.org/works?"

            + urllib.parse.urlencode(parametros)

        )

        datos = self.consultar_api(url)

        resultados = []

        elementos = (

            datos.get("message", {})

            .get("items", [])

        )

        for item in elementos:

            autores = []

            for autor in item.get("author", []):

                nombre = " ".join(

                    filter(

                        None,

                        [

                            autor.get("given"),

                            autor.get("family")

                        ]

                    )

                )

                if nombre:

                    autores.append(nombre)

            titulo = item.get("title", [""])

            resultados.append({

                "proveedor": "Crossref",

                "titulo": titulo[0] if titulo else "",

                "autores": autores,

                "fecha": item.get("created", {})

                .get("date-time"),

                "doi": item.get("DOI"),

                "citas": None,

                "url": item.get("URL")

            })

        return resultados

    # ========================================================

    # SEMANTIC SCHOLAR

    # ========================================================

    def buscar_semantic_scholar(self, pregunta):

        parametros = {

            "query": pregunta,

            "limit": self.limite,

            "fields": (

                "title,authors,year,abstract,"

                "url,citationCount,externalIds"

            )

        }

        url = (

            "https://api.semanticscholar.org/"

            "graph/v1/paper/search?"

            + urllib.parse.urlencode(parametros)

        )

        headers = {}

        if self.semantic_key:

            headers["x-api-key"] = (

                self.semantic_key

            )

        datos = self.consultar_api(

            url,

            headers

        )

        resultados = []

        for item in datos.get("data", []):

            autores = [

                autor.get("name")

                for autor in item.get("authors", [])

            ]

            externos = item.get(

                "externalIds", {}

            ) or {}

            resultados.append({

                "proveedor": "Semantic Scholar",

                "titulo": item.get("title"),

                "autores": autores,

                "fecha": item.get("year"),

                "doi": externos.get("DOI"),

                "citas": item.get(

                    "citationCount"

                ),

                "url": item.get("url"),

                "resumen": item.get("abstract")

            })

        return resultados

    # ========================================================

    # ELIMINACIÓN DE DUPLICADOS

    # ========================================================

    def eliminar_duplicados(self, resultados):

        unicos = {}

        for item in resultados:

            doi = (

                item.get("doi") or ""

            ).lower().strip()

            titulo = re.sub(

                r"[^a-z0-9]+",

                " ",

                (item.get("titulo") or "").lower()

            ).strip()

            clave = doi or titulo

            if not clave:

                continue

            if clave not in unicos:

                item["procedencias"] = [

                    item["proveedor"]

                ]

                unicos[clave] = item

            else:

                actual = unicos[clave]

                if (

                    item["proveedor"]

                    not in actual["procedencias"]

                ):

                    actual["procedencias"].append(

                        item["proveedor"]

                    )

                if (

                    not actual.get("resumen")

                    and item.get("resumen")

                ):

                    actual["resumen"] = (

                        item["resumen"]

                    )

        return list(unicos.values())

    # ========================================================
    # ========================================================

    # EVALUADOR DE RELEVANCIA DOCUMENTAL

    # ========================================================

    def evaluar_relevancia(self, pregunta, documento):

        palabras_vacias = {

            "de", "la", "el", "los", "las", "un", "una",

            "unos", "unas", "y", "o", "en", "con", "por",

            "para", "del", "al", "que", "se", "su", "sus",

            "desde", "hasta", "entre", "sobre", "como",

            "actuales", "actual", "investiga", "investigacion",

            "relacion", "fundamentos", "cientificos"

        }

        def extraer_palabras(texto):

            texto = (texto or "").lower()

            return {

                palabra

                for palabra in re.findall(

                    r"[a-záéíóúüñ0-9]+",

                    texto

                )

                if len(palabra) > 2

                and palabra not in palabras_vacias

            }

        terminos = extraer_palabras(pregunta)

        titulo = extraer_palabras(documento.get("titulo"))

        resumen = extraer_palabras(documento.get("resumen"))

        if not terminos:

            return 0

        coincidencias_titulo = len(terminos & titulo)

        coincidencias_resumen = len(terminos & resumen)

        cobertura_titulo = coincidencias_titulo / len(terminos)

        cobertura_resumen = coincidencias_resumen / len(terminos)

        if resumen:

            puntuacion = (

                cobertura_titulo * 70

                + cobertura_resumen * 30

            )

        else:

            puntuacion = cobertura_titulo * 100

        return round(min(puntuacion, 100), 2)

    def clasificar_relevancia(self, puntuacion):

        if puntuacion >= 50:

            return "relevante"

        if puntuacion >= 20:

            return "parcialmente relevante"

        return "irrelevante"

    def ordenar_por_relevancia(self, pregunta, resultados):

        for documento in resultados:

            puntuacion = self.evaluar_relevancia(

                pregunta,

                documento

            )

            documento["relevancia"] = puntuacion

            documento["clasificacion"] = (

                self.clasificar_relevancia(puntuacion)

            )

        return sorted(

            resultados,

            key=lambda documento: documento["relevancia"],

            reverse=True

        )
    # MOTOR PRINCIPAL DE BÚSQUEDA

    # ========================================================

    def buscar(self, pregunta, fuentes=None):

        if not isinstance(pregunta, str):

            raise ValueError(

                "La pregunta debe ser texto."

            )

        pregunta = pregunta.strip()

        if len(pregunta) < 3:

            raise ValueError(

                "La pregunta es demasiado corta."

            )

        if len(pregunta) > 500:

            pregunta = pregunta[:500]

        proveedores = {

            "openalex": self.buscar_openalex,

            "crossref": self.buscar_crossref,

            "semantic_scholar":

                self.buscar_semantic_scholar

        }

        seleccionados = (

            [f.lower() for f in fuentes]

            if fuentes else list(proveedores)

        )

        if not seleccionados:

            seleccionados = list(proveedores)

        if len(set(seleccionados)) != len(seleccionados):

            raise ValueError(

                "Hay proveedores duplicados."

            )

        desconocidos = (

            set(seleccionados) - set(proveedores)

        )

        if desconocidos:

            raise ValueError(

                "Proveedores desconocidos: "

                + ", ".join(sorted(desconocidos))

            )

        resultados = []

        estados = {}

        with ThreadPoolExecutor(

            max_workers=len(seleccionados)

        ) as executor:

            tareas = {

                executor.submit(

                    proveedores[nombre],

                    pregunta

                ): nombre

                for nombre in seleccionados

            }

            for tarea in as_completed(tareas):

                nombre = tareas[tarea]

                try:

                    datos = tarea.result()

                    resultados.extend(datos)

                    estados[nombre] = {

                        "estado": "correcto",

                        "resultados": len(datos)

                    }

                except Exception as error:

                    logger.warning(

                        "Error en %s: %s",

                        nombre,

                        type(error).__name__

                    )

                    estados[nombre] = {

                        "estado": "error",

                        "error": str(error)[:150]

                    }

            resultados = self.eliminar_duplicados(

            resultados

        )

        resultados = self.ordenar_por_relevancia(

            pregunta,

            resultados

        )    resultados = self.eliminar_duplicados(
resultados = self.ordenar_por_relevancia(

    pregunta,

    resultados

)
            resultados

        )

        disponibles = sum(

            1 for estado in estados.values()

            if estado["estado"] == "correcto"

        )

        if disponibles == len(seleccionados):

            estado_general = "correcto"

        elif disponibles > 0:

            estado_general = "parcial"

        else:

            estado_general = "sin_resultados"

        return {

            "sistema": "NÉMESIS AI",

            "motor": "BuscadorDocumentalV3",

            "version": VERSION,

            "consulta": pregunta,

            "estado": estado_general,

            "total": len(resultados),

            "proveedores": estados,

            "resultados": resultados,

            "nota": (

                "Los resultados documentales requieren "

                "verificación antes de considerarse "

                "evidencia científica."

            )

        }

# ============================================================

# FIN BUSCADOR DOCUMENTAL 3.0

# ============================================================
