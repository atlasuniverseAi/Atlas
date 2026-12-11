class VerificadorEvidencias:

    def __init__(self):

        self.nombre = "Verificador NÉMESIS"

    def clasificar(self, informacion):

        categorias = {

            "hecho": "Requiere pruebas verificables",

            "hipotesis": "Explicacion pendiente de confirmar",

            "indicio": "Elemento que puede orientar una investigacion",

            "especulacion": "Afirmacion sin pruebas suficientes"

        }

        return {

            "informacion": informacion,

            "categorias": categorias,

            "estado": "Pendiente de verificacion"

        }

    def evaluar_fuente(self, fuente):

        criterios = [

            "Autor identificado",

            "Fecha de publicacion",

            "Evidencias disponibles",

            "Fuentes independientes",

            "Posibles conflictos de interes"

        ]

        return {

            "fuente": fuente,

            "criterios": criterios

        }

if __name__ == "__main__":

    verificador = VerificadorEvidencias()

    resultado = verificador.clasificar(

        "Ejemplo de afirmacion pendiente de investigar"

    )

    print(resultado)
