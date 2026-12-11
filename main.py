from nemesis import NemesisAI

from motor_investigacion import MotorInvestigacion

from verificador_evidencias import VerificadorEvidencias

from contraste_fuentes import ContrasteFuentes

class NemesisSistema:

    def __init__(self):

        self.identidad = NemesisAI()

        self.motor = MotorInvestigacion()

        self.verificador = VerificadorEvidencias()

        self.contraste = ContrasteFuentes()

    def investigar(self, pregunta, fuentes=None):

        if fuentes is None:

            fuentes = []

        identidad = self.identidad.investigar(pregunta)

        analisis = self.motor.analizar_pregunta(pregunta)

        verificacion = self.verificador.clasificar(pregunta)

        contraste = self.contraste.comparar(fuentes)

        resultado = {

            "nombre": "NÉMESIS AI",

            "pregunta": pregunta,

            "identidad": identidad,

            "analisis": analisis,

            "verificacion": verificacion,

            "contraste": contraste,

            "estado": "Sistema integrado en fase de pruebas"

        }

        return resultado

if __name__ == "__main__":

    nemesis = NemesisSistema()

    resultado = nemesis.investigar(

        "¿Qué evidencias respaldan esta afirmación?"

    )

    print(resultado)
