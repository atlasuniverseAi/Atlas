import re

import unicodedata

from itertools import combinations

class ContrasteFuentes:

    def __init__(self):

        self.nombre = "Contraste de Fuentes NÉMESIS"

        self.negaciones = {

            "no", "nunca", "jamas", "tampoco",

            "ningun", "ninguna", "ni"

        }

        self.opuestos = {

            ("aumento", "disminucion"),

            ("aumenta", "disminuye"),

            ("subio", "bajo"),

            ("positivo", "negativo"),

            ("verdadero", "falso"),

            ("existe", "inexiste"),

            ("confirma", "desmiente"),

            ("acepta", "rechaza"),

            ("apoya", "contradice")

        }

    def normalizar(self, texto):

        texto = unicodedata.normalize("NFD", texto.lower())

        texto = "".join(

            c for c in texto

            if unicodedata.category(c) != "Mn"

        )

        return texto

    def extraer_contenido(self, fuente):

        if isinstance(fuente, str):

            return fuente, None

        if isinstance(fuente, dict):

            contenido = fuente.get(

                "contenido",

                fuente.get("texto", "")

            )

            return contenido, fuente

        return "", None

    def dividir_oraciones(self, texto):

        if not isinstance(texto, str):

            return []

        return [

            frase.strip()

            for frase in re.split(

                r"(?<=[.!?])\s+",

                texto

            )

            if frase.strip()

        ]

    def obtener_palabras(self, texto):

        texto = self.normalizar(texto)

        return set(

            re.findall(r"\b[a-z0-9]+\b", texto)

        )

    def comparar_oraciones(self, texto_a, texto_b):

        palabras_a = self.obtener_palabras(texto_a)

        palabras_b = self.obtener_palabras(texto_b)

        if not palabras_a or not palabras_b:

            return 0

        comunes = palabras_a & palabras_b

        total = palabras_a | palabras_b

        return len(comunes) / len(total)

    def detectar_negacion(self, texto):

        palabras = self.obtener_palabras(texto)

        return bool(palabras & self.negaciones)

    def detectar_opuestos(self, texto_a, texto_b):

        palabras_a = self.obtener_palabras(texto_a)

        palabras_b = self.obtener_palabras(texto_b)

        for positivo, negativo in self.opuestos:

            if (

                positivo in palabras_a

                and negativo in palabras_b

            ):

                return True

            if (

                negativo in palabras_a

                and positivo in palabras_b

            ):

                return True

        return False

    def comparar(self, fuentes):

        if not isinstance(fuentes, list):

            raise TypeError("Las fuentes deben ser una lista.")

        resultado = {

            "fuentes_analizadas": fuentes,

            "coincidencias": [],

            "contradicciones": [],

            "independencia": self.evaluar_independencia(fuentes),

            "conclusion": "",

            "limitaciones": []

        }

        documentos = []

        for indice, fuente in enumerate(fuentes):

            contenido, metadatos = self.extraer_contenido(

                fuente

            )

            if not isinstance(contenido, str) or not contenido.strip():

                resultado["limitaciones"].append(

                    f"Fuente {indice + 1}: sin contenido verificable."

                )

                continue

            documentos.append({

                "indice": indice,

                "contenido": contenido,

                "oraciones": self.dividir_oraciones(contenido)

            })

        if len(documentos) < 2:

            resultado["conclusion"] = (

                "Información insuficiente para contrastar "

                "dos o más fuentes con contenido."

            )

            return resultado

        for doc_a, doc_b in combinations(documentos, 2):

            for frase_a in doc_a["oraciones"]:

                for frase_b in doc_b["oraciones"]:

                    similitud = self.comparar_oraciones(

                        frase_a,

                        frase_b

                    )

                    if similitud >= 0.70:

                        negaciones_distintas = (

                            self.detectar_negacion(frase_a)

                            != self.detectar_negacion(frase_b)

                        )

                        opuestos = self.detectar_opuestos(

                            frase_a,

                            frase_b

                        )

                        if negaciones_distintas or opuestos:

                            resultado["contradicciones"].append({

                                "fuente_a": doc_a["indice"] + 1,

                                "fuente_b": doc_b["indice"] + 1,

                                "afirmacion_a": frase_a,

                                "afirmacion_b": frase_b,

                                "similitud": round(similitud, 3),

                                "estado": "Posible contradicción"

                            })

                        else:

                            resultado["coincidencias"].append({

                                "fuente_a": doc_a["indice"] + 1,

                                "fuente_b": doc_b["indice"] + 1,

                                "afirmacion_a": frase_a,

                                "afirmacion_b": frase_b,

                                "similitud": round(similitud, 3)

                            })

        if resultado["contradicciones"]:

            resultado["conclusion"] = (

                "Se han detectado posibles contradicciones "

                "que requieren revisión y verificación."

            )

        elif resultado["coincidencias"]:

            resultado["conclusion"] = (

                "Se han encontrado coincidencias textuales. "

                "No demuestran por sí solas que las afirmaciones "

                "sean verdaderas."

            )

        else:

            resultado["conclusion"] = (

                "No se han encontrado coincidencias ni "

                "contradicciones mediante los criterios "

                "textuales utilizados."

            )

        return resultado

    def evaluar_independencia(self, fuentes):

        evaluacion = {

            "fuentes": fuentes,

            "criterios": [

                "Autoría diferente",

                "Origen de la información",

                "Evidencias independientes",

                "Referencias compartidas",

                "Posibles intereses comunes"

            ],

            "estado": "No verificada",

            "observaciones": []

        }

        if len(fuentes) < 2:

            evaluacion["observaciones"].append(

                "Se necesitan al menos dos fuentes."

            )

            return evaluacion

        autores = []

        origenes = []

        for fuente in fuentes:

            if isinstance(fuente, dict):

                autor = fuente.get("autor")

                origen = fuente.get("origen")

                if autor:

                    autores.append(str(autor).lower())

                if origen:

                    origenes.append(str(origen).lower())

        if len(autores) != len(fuentes):

            evaluacion["observaciones"].append(

                "Faltan datos de autoría."

            )

        elif len(set(autores)) < len(autores):

            evaluacion["observaciones"].append(

                "Se han encontrado autores repetidos."

            )

        if len(origenes) != len(fuentes):

            evaluacion["observaciones"].append(

                "Faltan datos sobre el origen de algunas fuentes."

            )

        elif len(set(origenes)) < len(origenes):

            evaluacion["observaciones"].append(

                "Se han encontrado orígenes repetidos."

            )

        evaluacion["observaciones"].append(

            "La independencia real requiere comprobar "

            "las referencias y evidencias originales."

        )

        return evaluacion

if __name__ == "__main__":

    contraste = ContrasteFuentes()

    fuentes = [

        {

            "autor": "Autor A",

            "origen": "Documento A",

            "contenido": "El agua contiene hidrogeno."

        },

        {

            "autor": "Autor B",

            "origen": "Documento B",

            "contenido": "El agua contiene hidrogeno."

        }

    ]

    resultado = contraste.comparar(fuentes)

    print(resultado)
 
