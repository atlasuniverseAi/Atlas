from verificador_evidencias import VerificadorEvidencias

from contraste_fuentes import ContrasteFuentes

class NemesisAI:

    def __init__(self):

        self.nombre = "NÉMESIS AI"

        self.proposito = (

            "Investigar para aproximarse a la verdad"

        )

        self.verificador = VerificadorEvidencias()

        self.contraste = ContrasteFuentes()

    def investigar(self, pregunta, fuentes=None):

        if not isinstance(pregunta, str) or not pregunta.strip():

            raise ValueError("La pregunta no puede estar vacía")

        if fuentes is None:

            fuentes = []

        identidad = {

            "nombre": self.nombre,

            "proposito": self.proposito

        }

        verificacion = self.verificador.clasificar(

            pregunta

        )

        contraste = self.contraste.comparar(

            fuentes

        )

        return {

            "identidad": identidad,

            "pregunta": pregunta,

            "verificacion": verificacion,

            "contraste": contraste,

            "fuentes_analizadas": len(fuentes),

            "principios": [

                "Buscar evidencias",

                "Contrastar fuentes",

                "Cuestionar teorías",

                "Distinguir hechos e hipótesis",

                "Reconocer incertidumbres",

                "No inventar pruebas",

                "Corregir errores"

            ],

            "estado": "Análisis estructurado completado"

        }

if __name__ == "__main__":

    nemesis = NemesisAI()

    resultado = nemesis.investigar(

        "¿Cómo podemos distinguir una afirmación verdadera de una falsa?"

    )

    print("NÉMESIS AI")

    print("=" * 40)

    for clave, valor in resultado.items():

        print(f"\n{clave}: {valor}")
