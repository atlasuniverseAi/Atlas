import re

import unicodedata

class MotorInvestigacion:

    def __init__(self):

        self.nombre = "Motor Investigador NÉMESIS"

        self.principios = [

            "No aceptar afirmaciones sin pruebas",

            "Cuestionar las teorías aceptadas y alternativas",

            "Contrastar fuentes independientes",

            "Detectar contradicciones",

            "Reconocer la incertidumbre",

            "Corregir conclusiones ante nuevas evidencias"

        ]

        self.clasificaciones = [

            "Hecho demostrado",

            "Hipótesis",

            "Indicio",

            "Especulación"

        ]

    def normalizar(self, texto):

        texto = texto.lower()

        texto = unicodedata.normalize(

            "NFD", texto

        )

        texto = "".join(

            caracter for caracter in texto

            if unicodedata.category(caracter) != "Mn"

        )

        return texto

    def extraer_terminos(self, pregunta):

        palabras = re.findall(

            r"\b[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ0-9]+\b",

            pregunta

        )

        palabras_vacias = {

            "como", "que", "quien", "cuando",

            "donde", "porque", "para", "por",

            "una", "uno", "unos", "unas",

            "los", "las", "del", "con",

            "esta", "este", "eso", "son",

            "hay", "fue", "ser", "se"

        }

        terminos = []

        for palabra in palabras:

            normalizada = self.normalizar(palabra)

            if normalizada not in palabras_vacias:

                if normalizada not in terminos:

                    terminos.append(normalizada)

        return terminos

    def analizar_pregunta(self, pregunta):

        if not isinstance(pregunta, str):

            raise TypeError(

                "La pregunta debe ser un texto."

            )

        pregunta = pregunta.strip()

        if not pregunta:

            raise ValueError(

                "La pregunta no puede estar vacía."

            )

        terminos = self.extraer_terminos(pregunta)

        objetivos = [

            "Identificar exactamente qué se afirma",

            "Determinar qué pruebas respaldan la afirmación",

            "Localizar fuentes fiables y originales",

            "Buscar evidencias a favor y en contra",

            "Contrastar fuentes independientes",

            "Detectar contradicciones y posibles sesgos",

            "Evaluar la calidad de las pruebas",

            "Establecer qué aspectos siguen sin demostrarse"

        ]

        plan = [

            "Definir la pregunta de investigación",

            "Identificar las afirmaciones principales",

            "Buscar documentación y evidencias",

            "Examinar las fuentes originales",

            "Comparar explicaciones alternativas",

            "Evaluar los resultados",

            "Formular una conclusión provisional"

        ]

        return {

            "motor": self.nombre,

            "pregunta": pregunta,

            "terminos_clave": terminos,

            "objetivos": objetivos,

            "plan_investigacion": plan,

            "principios": self.principios,

            "clasificaciones": self.clasificaciones,

            "criterios_de_evaluacion": [

                "Autenticidad de las pruebas",

                "Fiabilidad de las fuentes",

                "Independencia de las evidencias",

                "Reproducibilidad",

                "Coherencia de los resultados",

                "Existencia de explicaciones alternativas"

            ],

            "estado": "Analisis preliminar completado",

            "limitacion": (

                "Este modulo prepara y estructura "

                "la investigacion. Todavia no realiza "

                "busquedas externas ni verifica pruebas reales."

            )

        }

if __name__ == "__main__":

    motor = MotorInvestigacion()

    resultado = motor.analizar_pregunta(

        "¿Qué evidencias respaldan la existencia "

        "de antiguas civilizaciones desconocidas?"

    )

    print(resultado)
