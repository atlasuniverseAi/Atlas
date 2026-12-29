
import json

import logging

from datetime import datetime, timezone

from nemesis import NemesisAI

from motor_investigacion import MotorInvestigacion

from verificador_evidencias import VerificadorEvidencias

from contraste_fuentes import ContrasteFuentes

from motor_aprendizaje import MotorAprendizaje

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("NEMESIS")

class NemesisSistema:

    VERSION = "4.0"

    def __init__(self):

        self.identidad = NemesisAI()

        self.motor = MotorInvestigacion()

        self.verificador = VerificadorEvidencias()

        self.contraste = ContrasteFuentes()

        self.aprendizaje = MotorAprendizaje()

        logger.info("NÉMESIS AI iniciado")

    def fecha_actual(self):

        return datetime.now(

            timezone.utc

        ).isoformat()

    def recuperar_memoria(self, pregunta):

        try:

            return self.aprendizaje.recordar(

                pregunta,

                limite=10

            )

        except Exception as error:

            logger.error(

                "Error recuperando memoria: %s",

                error

            )

            return []

    def registrar_conocimiento(

        self,

        pregunta,

        resultado,

        fuentes

    ):

        try:

            contenido = json.dumps(

                resultado,

                ensure_ascii=False,

                default=str

            )

            registro = self.aprendizaje.registrar(

                tema="Investigación general",

                afirmacion=pregunta,

                contenido=contenido

            )

            if registro["estado"] == "duplicado":

                return {

                    "estado": "conocimiento existente",

                    "id": registro["id"]

                }

            identificador = registro["id"]

            for indice, fuente in enumerate(fuentes):

                if isinstance(fuente, dict):

                    nombre = fuente.get(

                        "fuente",

                        fuente.get(

                            "autor",

                            f"Fuente {indice + 1}"

                        )

                    )

                    url = fuente.get("url", "")

                    fragmento = fuente.get(

                        "contenido",

                        fuente.get("texto", "")

                    )

                    posicion = fuente.get(

                        "posicion", 0

                    )

                    fiabilidad = fuente.get(

                        "fiabilidad", 0.5

                    )

                    tipo = fuente.get(

                        "tipo", "documental"

                    )

                else:

                    nombre = str(fuente)

                    url = ""

                    fragmento = str(fuente)

                    posicion = 0

                    fiabilidad = 0.5

                    tipo = "documental"

                if posicion not in (-1, 0, 1):

                    posicion = 0

                try:

                    fiabilidad = float(fiabilidad)

                except (ValueError, TypeError):

                    fiabilidad = 0.5

                fiabilidad = max(

                    0.0,

                    min(1.0, fiabilidad)

                )

                self.aprendizaje.agregar_evidencia(

                    conocimiento_id=identificador,

                    fuente=str(nombre),

                    posicion=posicion,

                    fiabilidad=fiabilidad,

                    url=str(url),

                    fragmento=str(fragmento),

                    tipo_fuente=str(tipo)

                )

            evaluacion = self.aprendizaje.evaluar(

                identificador,

                razon="Evaluación preliminar automática"

            )

            return {

                "estado": "registrado",

                "id": identificador,

                "evaluacion": evaluacion

            }

        except Exception as error:

            logger.exception(

                "Error registrando conocimiento"

            )

            return {

                "estado": "error",

                "mensaje": str(error)

            }

    def investigar(self, pregunta, fuentes=None):

        if not isinstance(pregunta, str):

            raise TypeError(

                "La pregunta debe ser un texto"

            )

        pregunta = pregunta.strip()

        if not pregunta:

            raise ValueError(

                "La pregunta no puede estar vacía"

            )

        if fuentes is None:

            fuentes = []

        if not isinstance(fuentes, list):

            raise TypeError(

                "Las fuentes deben ser una lista"

            )

        logger.info(

            "Nueva investigación: %s",

            pregunta

        )

        memoria = self.recuperar_memoria(

            pregunta

        )

        identidad = self.identidad.investigar(

            pregunta

        )

        analisis = self.motor.analizar_pregunta(

            pregunta

        )

        verificacion = self.verificador.clasificar(

            pregunta

        )

        contraste = self.contraste.comparar(

            fuentes

        )

        resultado = {

            "nombre": "NÉMESIS AI",

            "version": self.VERSION,

            "fecha": self.fecha_actual(),

            "pregunta": pregunta,

            "identidad": identidad,

            "analisis": analisis,

            "verificacion": verificacion,

            "contraste": contraste,

            "memoria_previa": memoria,

            "estado": "Investigación completada"

        }

        aprendizaje = self.registrar_conocimiento(

            pregunta,

            resultado,

            fuentes

        )

        resultado["aprendizaje"] = aprendizaje

        resultado["criterios"] = {

            "distinguir_hechos_de_hipotesis": True,

            "conservar_evidencias_contrarias": True,

            "evitar_validacion_automatica": True,

            "reconocer_incertidumbre": True

        }

        return resultado

    def consultar_memoria(self, tema):

        return self.aprendizaje.recordar(

            tema,

            limite=20

        )

    def buscar_conocimientos(self, texto):

        return self.aprendizaje.buscar(

            texto,

            limite=20

        )

    def consultar_pendientes(self):

        return self.aprendizaje.pendientes()

    def consultar_estadisticas(self):

        return self.aprendizaje.estadisticas()

    def consultar_evidencias(self, identificador):

        return self.aprendizaje.obtener_evidencias(

            identificador

        )

    def consultar_historial(self, identificador):

        return self.aprendizaje.historial(

            identificador

        )

    def validar_conocimiento(

        self,

        identificador,

        confianza,

        justificacion

    ):

        return self.aprendizaje.validar(

            identificador,

            confianza,

            justificacion

        )
    def autodiagnostico(self):

        informe = {

            "sistema": "NÉMESIS AI",

            "version": self.VERSION,

            "fecha": self.fecha_actual(),

            "componentes": {},

            "base_datos": {},

            "errores": [],

            "estado_general": "PENDIENTE"

        }

        componentes = {

            "identidad": (

                self.identidad,

                ["investigar"]

            ),

            "investigacion": (

                self.motor,

                ["analizar_pregunta"]

            ),

            "verificacion": (

                self.verificador,

                ["clasificar"]

            ),

            "contraste": (

                self.contraste,

                ["comparar"]

            ),

            "aprendizaje": (

                self.aprendizaje,

                [

                    "registrar",

                    "recordar",

                    "buscar",

                    "evaluar",

                    "estadisticas"

                ]

            )

        }

        for nombre, (motor, metodos) in componentes.items():

            correcto = motor is not None

            if correcto:

                correcto = all(

                    callable(getattr(motor, metodo, None))

                    for metodo in metodos

                )

            informe["componentes"][nombre] = (

                "OPERATIVO" if correcto else "ERROR"

            )

            if not correcto:

                informe["errores"].append(

                    f"Componente defectuoso: {nombre}"

                )

        try:

            estadisticas = self.aprendizaje.estadisticas()

            with self.aprendizaje.lock:

                integridad = self.aprendizaje.db.execute(

                    "PRAGMA integrity_check"

                ).fetchone()[0]

                tablas = self.aprendizaje.db.execute(

                    """

                    SELECT name

                    FROM sqlite_master

                    WHERE type = 'table'

                    """

                ).fetchall()

            nombres = {

                tabla["name"] for tabla in tablas

            }

            requeridas = {

                "conocimientos",

                "evidencias",

                "evaluaciones"

            }

            tablas_correctas = requeridas.issubset(nombres)

            informe["base_datos"] = {

                "integridad": integridad,

                "tablas_correctas": tablas_correctas,

                "estadisticas_disponibles": isinstance(

                    estadisticas, dict

                )

            }

            if integridad != "ok":

                informe["errores"].append(

                    "Error de integridad en SQLite"

                )

            if not tablas_correctas:

                informe["errores"].append(

                    "Faltan tablas de aprendizaje"

                )

        except Exception as error:

            informe["errores"].append(

                f"Error de memoria: {str(error)}"

            )

        if informe["errores"]:

            informe["estado_general"] = "DEGRADADO"

        else:

            informe["estado_general"] = "OPERATIVO"

        return informe
    def cerrar(self):

        self.aprendizaje.cerrar()

if __name__ == "__main__":

    nemesis = NemesisSistema()

    try:

        resultado = nemesis.investigar(

            "¿Qué evidencias respaldan esta afirmación?"

        )

        print(

            json.dumps(

                resultado,

                indent=4,

                ensure_ascii=False,

                default=str

            )

        )

        print("\nESTADÍSTICAS DE NÉMESIS")

        print(

            json.dumps(

                nemesis.consultar_estadisticas(),

                indent=4,

                ensure_ascii=False

            )

        )

    finally:

        nemesis.cerrar()
