# =====================================================

# NÉMESIS AI — BIBLIOTECA DE CONOCIMIENTO

# Versión 1.0.0

# =====================================================

import json

import uuid

import hashlib

import os

from pathlib import Path

from datetime import datetime, timezone

class BibliotecaConocimiento:

    VERSION = "1.0.0"

    CATEGORIAS = {

        "HECHO",

        "HIPOTESIS",

        "INDICIO",

        "ESPECULACION"

    }

    VALORACIONES = {

        "A FAVOR",

        "EN CONTRA",

        "NEUTRAL"

    }

    def __init__(self, directorio=None):

        self.raiz = Path(

            directorio or Path(__file__).parent

        ).resolve()

        self.carpeta = self.raiz / "biblioteca_nemesis"

        self.carpeta.mkdir(

            parents=True,

            exist_ok=True

        )

        self.archivo = self.carpeta / "conocimiento.json"

        if not self.archivo.exists():

            self._guardar([])

    def _leer(self):

        try:

            with self.archivo.open(

                "r",

                encoding="utf-8"

            ) as archivo:

                datos = json.load(archivo)

            if not isinstance(datos, list):

                raise ValueError("Formato de biblioteca incorrecto")

            return datos

        except json.JSONDecodeError as error:

            raise ValueError(

                "La biblioteca contiene JSON dañado"

            ) from error

    def _guardar(self, datos):

        temporal = self.archivo.with_suffix(".tmp")

        with temporal.open(

            "w",

            encoding="utf-8"

        ) as archivo:

            json.dump(

                datos,

                archivo,

                ensure_ascii=False,

                indent=4

            )

            archivo.flush()

            os.fsync(archivo.fileno())

        os.replace(temporal, self.archivo)

    def crear_investigacion(

        self,

        titulo,

        pregunta,

        categoria="HIPOTESIS"

    ):

        if categoria not in self.CATEGORIAS:

            raise ValueError("Categoría no válida")

        if not titulo.strip() or not pregunta.strip():

            raise ValueError("Título y pregunta obligatorios")

        investigaciones = self._leer()

        identificador = uuid.uuid4().hex[:12]

        registro = {

            "id": identificador,

            "titulo": titulo.strip(),

            "pregunta": pregunta.strip(),

            "categoria": categoria,

            "estado": "ABIERTA",

            "evidencias": [],

            "fecha_creacion": datetime.now(

                timezone.utc

            ).isoformat()

        }

        investigaciones.append(registro)

        self._guardar(investigaciones)

        return registro

    def añadir_evidencia(

        self,

        investigacion_id,

        descripcion,

        fuente,

        valoracion="NEUTRAL"

    ):

        if valoracion not in self.VALORACIONES:

            raise ValueError("Valoración no válida")

        if not descripcion.strip():

            raise ValueError("Descripción obligatoria")

        investigaciones = self._leer()

        for investigacion in investigaciones:

            if investigacion["id"] == investigacion_id:

                evidencia = {

                    "id": uuid.uuid4().hex[:12],

                    "descripcion": descripcion.strip(),

                    "fuente": fuente.strip(),

                    "valoracion": valoracion,

                    "fecha": datetime.now(

                        timezone.utc

                    ).isoformat()

                }

                investigacion["evidencias"].append(

                    evidencia

                )

                self._guardar(investigaciones)

                return evidencia

        raise ValueError("Investigación no encontrada")

    def consultar(self, investigacion_id):

        investigaciones = self._leer()

        for investigacion in investigaciones:

            if investigacion["id"] == investigacion_id:

                return investigacion

        return None

    def listar(self):

        return self._leer()

    def buscar(self, texto):

        termino = texto.lower().strip()

        return [

            investigacion

            for investigacion in self._leer()

            if termino in investigacion["titulo"].lower()

            or termino in investigacion["pregunta"].lower()

        ]

    def verificar_integridad(self):

        datos = self._leer()

        contenido = json.dumps(

            datos,

            ensure_ascii=False,

            sort_keys=True

        )

        huella = hashlib.sha256(

            contenido.encode("utf-8")

        ).hexdigest()

        return {

            "motor": "NÉMESIS KNOWLEDGE LIBRARY",

            "version": self.VERSION,

            "investigaciones": len(datos),

            "huella_sha256": huella,

            "integridad": "VERIFICADA"

        }
