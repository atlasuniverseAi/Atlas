class VerificadorEvidencias:

    def __init__(self):

        self.nombre = "Verificador NÉMESIS"

    def clasificar(self, informacion):

        if not isinstance(informacion, str) or not informacion.strip():

            raise ValueError("La información no puede estar vacía")

        return {

            "informacion": informacion,

            "estado": "Pendiente de verificacion",

            "categorias": {

                "hecho": "Requiere pruebas verificables",

                "hipotesis": "Explicacion pendiente de confirmar",

                "indicio": "Elemento que orienta la investigacion",

                "especulacion": "Sin pruebas suficientes"

            }

        }

    def evaluar_fuente(self, fuente):

        if not isinstance(fuente, str) or not fuente.strip():

            raise ValueError("La fuente no puede estar vacía")

        return {

            "fuente": fuente,

            "criterios": [

                "Autor identificado",

                "Fecha de publicacion",

                "Evidencias disponibles",

                "Fuentes independientes",

                "Posibles conflictos de interes"

            ],

            "estado": "Pendiente de evaluacion"

        }

if __name__ == "__main__":

    verificador = VerificadorEvidencias()

    resultado = verificador.clasificar(

        "Ejemplo de afirmacion pendiente de investigar"

    )

    print(resultado)
