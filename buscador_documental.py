import os
import json
from urllib.request import Request, urlopen

from urllib.parse import urlencode

from urllib.error import URLError, HTTPError

class BuscadorDocumental:

    def __init__(self):

        self.nombre = "Buscador Documental NÉMESIS"

        self.api = "https://api.openalex.org/works"

    def reconstruir_resumen(self, indice):

        if not indice:

            return ""

        palabras = []

        for palabra, posiciones in indice.items():

            for posicion in posiciones:

                palabras.append((posicion, palabra))

        palabras.sort(key=lambda x: x[0])

        return " ".join(palabra for _, palabra in palabras)

    def buscar(self, pregunta, limite=5):

        if not isinstance(pregunta, str) or not pregunta.strip():

            raise ValueError("La pregunta no puede estar vacía")

                limite = max(1, min(int(limite), 20))

        parametros = {

            "search": pregunta,

            "per-page": limite

        }

        api_key = os.environ.get("OPENALEX_API_KEY")

        if api_key:

            parametros["api_key"] = api_key

        url = f"{self.api}?{urlencode(parametros)}"
            "per-page": limite

        })

        url = f"{self.api}?{parametros}"

        solicitud = Request(

            url,

            headers={"User-Agent": "NEMESIS-AI/1.0"}

        )

        try:

            with urlopen(solicitud, timeout=20) as respuesta:

                datos = json.loads(respuesta.read().decode("utf-8"))

        except (HTTPError, URLError, TimeoutError) as error:

            return {

                "estado": "Error de conexión",

                "detalle": str(error),

                "resultados": []

            }

        resultados = []

        for obra in datos.get("results", []):

            autores = [

                autor.get("author", {}).get("display_name", "")

                for autor in obra.get("authorships", [])

            ]

            resultados.append({

                "titulo": obra.get("title"),

                "autores": autores,

                "año": obra.get("publication_year"),

                "doi": obra.get("doi"),

                "url": obra.get("primary_location", {})

                    .get("landing_page_url"),

                "citas": obra.get("cited_by_count", 0),

                "resumen": self.reconstruir_resumen(

                    obra.get("abstract_inverted_index")

                )

            })

        return {

            "buscador": self.nombre,

            "consulta": pregunta,

            "total_resultados": len(resultados),

            "estado": "Búsqueda completada",

            "resultados": resultados

        }
