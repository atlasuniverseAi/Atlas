import ast

import uuid

from pathlib import Path

from datetime import datetime, timezone

class MotorAutoEvolucion:

    VERSION = "1.0"

    def __init__(self, directorio=None):

        self.raiz = (

            Path(directorio).resolve()

            if directorio

            else Path(__file__).resolve().parent

        )

        self.zona_pruebas = self.raiz / "evolution_staging"

        self.zona_pruebas.mkdir(

            parents=True,

            exist_ok=True

        )

    def analizar_proyecto(self):

        archivos = list(self.raiz.glob("*.py"))

        errores = []

        observaciones = []

        for archivo in archivos:

            try:

                codigo = archivo.read_text(

                    encoding="utf-8"

                )

                ast.parse(codigo)

                if "TODO" in codigo:

                    observaciones.append({

                        "archivo": archivo.name,

                        "tipo": "TAREA_PENDIENTE"

                    })

            except SyntaxError as error:

                errores.append({

                    "archivo": archivo.name,

                    "linea": error.lineno,

                    "error": str(error)

                })

        return {

            "motor": "NÉMESIS EVOLUTION ENGINE",

            "version": self.VERSION,

            "fecha": datetime.now(

                timezone.utc

            ).isoformat(),

            "archivos_analizados": len(archivos),

            "errores": errores,

            "observaciones": observaciones,

            "estado": (

                "REQUIERE_REVISION"

                if errores

                else "ANALISIS_COMPLETADO"

            )

        }

    def proponer_cambio(

        self,

        nombre_archivo,

        codigo,

        motivo

    ):

        if (

            Path(nombre_archivo).name != nombre_archivo

            or not nombre_archivo.endswith(".py")

        ):

            raise ValueError("Nombre de archivo no válido")

        if not codigo.strip() or not motivo.strip():

            raise ValueError("Falta código o motivo")

        ast.parse(codigo)

        identificador = uuid.uuid4().hex[:10]

        destino = self.zona_pruebas / (

            f"{Path(nombre_archivo).stem}_{identificador}.py"

        )

        destino.write_text(

            codigo,

            encoding="utf-8"

        )

        return {

            "estado": "PROPUESTA_GUARDADA",

            "archivo": destino.name,

            "motivo": motivo,

            "sintaxis": "CORRECTA",

            "aprobacion_humana": "PENDIENTE"

        }
