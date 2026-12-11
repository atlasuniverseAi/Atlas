class MotorInvestigacion:

    def __init__(self):

        self.nombre = "Motor Investigador NÉMESIS"

    def analizar_pregunta(self, pregunta):

        analisis = {

            "pregunta": pregunta,

            "objetivo": "Buscar información verificable",

            "criterios": [

                "Identificar fuentes",

                "Buscar evidencias",

                "Contrastar afirmaciones",

                "Detectar contradicciones",

                "Evaluar incertidumbres"

            ],

            "clasificacion": [

                "Hecho demostrado",

                "Hipótesis",

                "Indicio",

                "Especulación"

            ]

        }

        return analisis

if __name__ == "__main__":

    motor = MotorInvestigacion()

    resultado = motor.analizar_pregunta(

        "¿Cómo podemos aproximarnos a la verdad?"

    )

    print(resultado
