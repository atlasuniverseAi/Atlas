
import sqlite3

import json

import hashlib

import threading

from datetime import datetime, timezone

class MotorAprendizaje:

    VERSION = "2.0"

    ESTADOS = (

        "pendiente",

        "verificado",

        "rechazado",

        "controvertido"

    )

    def __init__(self, ruta="nemesis_aprendizaje.db"):

        self.ruta = ruta

        self.lock = threading.RLock()

        self.db = sqlite3.connect(

            ruta,

            check_same_thread=False,

            timeout=30

        )

        self.db.row_factory = sqlite3.Row

        self.db.execute("PRAGMA journal_mode=WAL")

        self.db.execute("PRAGMA foreign_keys=ON")

        self.crear_tablas()

    def ahora(self):

        return datetime.now(

            timezone.utc

        ).isoformat()

    def crear_tablas(self):

        with self.lock:

            self.db.executescript("""

                CREATE TABLE IF NOT EXISTS conocimientos (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    tema TEXT NOT NULL,

                    afirmacion TEXT NOT NULL,

                    contenido TEXT NOT NULL,

                    huella TEXT UNIQUE NOT NULL,

                    estado TEXT DEFAULT 'pendiente',

                    confianza REAL DEFAULT 0,

                    numero_evidencias INTEGER DEFAULT 0,

                    fecha_creacion TEXT NOT NULL,

                    fecha_actualizacion TEXT NOT NULL

                );

                CREATE TABLE IF NOT EXISTS evidencias (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    conocimiento_id INTEGER NOT NULL,

                    fuente TEXT NOT NULL,

                    tipo_fuente TEXT DEFAULT 'documental',

                    url TEXT,

                    fragmento TEXT,

                    posicion INTEGER NOT NULL,

                    fiabilidad REAL DEFAULT 0.5,

                    fecha TEXT NOT NULL,

                    FOREIGN KEY(conocimiento_id)

                    REFERENCES conocimientos(id)

                    ON DELETE CASCADE

                );

                CREATE TABLE IF NOT EXISTS evaluaciones (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    conocimiento_id INTEGER NOT NULL,

                    confianza REAL NOT NULL,

                    resultado TEXT NOT NULL,

                    razon TEXT,

                    fecha TEXT NOT NULL,

                    FOREIGN KEY(conocimiento_id)

                    REFERENCES conocimientos(id)

                    ON DELETE CASCADE

                );

                CREATE INDEX IF NOT EXISTS

                idx_conocimientos_tema

                ON conocimientos(tema);

                CREATE INDEX IF NOT EXISTS

                idx_conocimientos_estado

                ON conocimientos(estado);

                CREATE INDEX IF NOT EXISTS

                idx_evidencias_conocimiento

                ON evidencias(conocimiento_id);

            """)

            self.db.commit()

    def generar_huella(self, tema, afirmacion):

        texto = (

            tema.strip().lower()

            + "|"

            + afirmacion.strip().lower()

        )

        return hashlib.sha256(

            texto.encode("utf-8")

        ).hexdigest()

    def registrar(

        self,

        tema,

        afirmacion,

        contenido

    ):

        if not tema or not afirmacion or not contenido:

            raise ValueError(

                "Tema, afirmación y contenido son obligatorios"

            )

        huella = self.generar_huella(

            tema,

            afirmacion

        )

        fecha = self.ahora()

        with self.lock:

            existente = self.db.execute(

                """

                SELECT id FROM conocimientos

                WHERE huella = ?

                """,

                (huella,)

            ).fetchone()

            if existente:

                return {

                    "estado": "duplicado",

                    "id": existente["id"]

                }

            cursor = self.db.execute(

                """

                INSERT INTO conocimientos

                (

                    tema,

                    afirmacion,

                    contenido,

                    huella,

                    fecha_creacion,

                    fecha_actualizacion

                )

                VALUES (?, ?, ?, ?, ?, ?)

                """,

                (

                    tema,

                    afirmacion,

                    contenido,

                    huella,

                    fecha,

                    fecha

                )

            )

            self.db.commit()

            return {

                "estado": "pendiente",

                "id": cursor.lastrowid,

                "mensaje": "Conocimiento registrado"

            }

    def agregar_evidencia(

        self,

        conocimiento_id,

        fuente,

        posicion,

        fiabilidad=0.5,

        url="",

        fragmento="",

        tipo_fuente="documental"

    ):

        if posicion not in (-1, 0, 1):

            raise ValueError(

                "Posición: 1 a favor, -1 en contra, 0 neutral"

            )

        if not 0 <= fiabilidad <= 1:

            raise ValueError(

                "La fiabilidad debe estar entre 0 y 1"

            )

        with self.lock:

            conocimiento = self.db.execute(

                """

                SELECT id FROM conocimientos

                WHERE id = ?

                """,

                (conocimiento_id,)

            ).fetchone()

            if not conocimiento:

                raise ValueError(

                    "Conocimiento inexistente"

                )

            self.db.execute(

                """

                INSERT INTO evidencias

                (

                    conocimiento_id,

                    fuente,

                    tipo_fuente,

                    url,

                    fragmento,

                    posicion,

                    fiabilidad,

                    fecha

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?)

                """,

                (

                    conocimiento_id,

                    fuente,

                    tipo_fuente,

                    url,

                    fragmento,

                    posicion,

                    fiabilidad,

                    self.ahora()

                )

            )

            self.db.execute(

                """

                UPDATE conocimientos

                SET numero_evidencias = (

                    SELECT COUNT(*)

                    FROM evidencias

                    WHERE conocimiento_id = ?

                ),

                fecha_actualizacion = ?

                WHERE id = ?

                """,

                (

                    conocimiento_id,

                    self.ahora(),

                    conocimiento_id

                )

            )

            self.db.commit()

            return {

                "mensaje": "Evidencia incorporada"

            }

    def calcular_confianza(self, conocimiento_id):

        with self.lock:

            evidencias = self.db.execute(

                """

                SELECT posicion, fiabilidad

                FROM evidencias

                WHERE conocimiento_id = ?

                """,

                (conocimiento_id,)

            ).fetchall()

        a_favor = 0

        en_contra = 0

        for evidencia in evidencias:

            peso = evidencia["fiabilidad"]

            if evidencia["posicion"] == 1:

                a_favor += peso

            elif evidencia["posicion"] == -1:

                en_contra += peso

        total = a_favor + en_contra

        if total == 0:

            confianza = 0.0

        else:

            confianza = a_favor / total

        resultado = {

            "confianza": round(confianza, 4),

            "evidencias_favor": round(a_favor, 4),

            "evidencias_contra": round(en_contra, 4),

            "total_evidencias": len(evidencias),

            "equilibrio": (

                "favorable"

                if a_favor > en_contra

                else "desfavorable"

                if en_contra > a_favor

                else "equilibrado"

            )

        }

        return resultado

    def evaluar(self, conocimiento_id, razon=""):

        calculo = self.calcular_confianza(

            conocimiento_id

        )

        confianza = calculo["confianza"]

        favor = calculo["evidencias_favor"]

        contra = calculo["evidencias_contra"]

        if favor > 0 and contra > 0:

            estado = "controvertido"

        else:

            estado = "pendiente"

        with self.lock:

            self.db.execute(

                """

                UPDATE conocimientos

                SET confianza = ?,

                    estado = ?,

                    fecha_actualizacion = ?

                WHERE id = ?

                """,

                (

                    confianza,

                    estado,

                    self.ahora(),

                    conocimiento_id

                )

            )

            self.db.execute(

                """

                INSERT INTO evaluaciones

                (

                    conocimiento_id,

                    confianza,

                    resultado,

                    razon,

                    fecha

                )

                VALUES (?, ?, ?, ?, ?)

                """,

                (

                    conocimiento_id,

                    confianza,

                    estado,

                    razon,

                    self.ahora()

                )

            )

            self.db.commit()

        calculo["estado"] = estado

        return calculo

    def validar(

        self,

        conocimiento_id,

        confianza,

        razon

    ):

        if not 0 <= confianza <= 1:

            raise ValueError(

                "Confianza entre 0 y 1"

            )

        if not razon.strip():

            raise ValueError(

                "La validación necesita una justificación"

            )

        with self.lock:

            evidencia = self.db.execute(

                """

                SELECT COUNT(*) AS total

                FROM evidencias

                WHERE conocimiento_id = ?

                """,

                (conocimiento_id,)

            ).fetchone()

            if evidencia["total"] == 0:

                raise ValueError(

                    "No se puede validar sin evidencias"

                )

            self.db.execute(

                """

                UPDATE conocimientos

                SET estado = 'verificado',

                    confianza = ?,

                    fecha_actualizacion = ?

                WHERE id = ?

                """,

                (

                    confianza,

                    self.ahora(),

                    conocimiento_id

                )

            )

            self.db.execute(

                """

                INSERT INTO evaluaciones

                (

                    conocimiento_id,

                    confianza,

                    resultado,

                    razon,

                    fecha

                )

                VALUES (?, ?, ?, ?, ?)

                """,

                (

                    conocimiento_id,

                    confianza,

                    "verificado",

                    razon,

                    self.ahora()

                )

            )

            self.db.commit()

            return {

                "estado": "verificado",

                "confianza": confianza

            }

    def rechazar(self, conocimiento_id, razon):

        if not razon.strip():

            raise ValueError(

                "Es necesario justificar el rechazo"

            )

        with self.lock:

            self.db.execute(

                """

                UPDATE conocimientos

                SET estado = 'rechazado',

                    fecha_actualizacion = ?

                WHERE id = ?

                """,

                (

                    self.ahora(),

                    conocimiento_id

                )

            )

            self.db.execute(

                """

                INSERT INTO evaluaciones

                (

                    conocimiento_id,

                    confianza,

                    resultado,

                    razon,

                    fecha

                )

                VALUES (?, ?, ?, ?, ?)

                """,

                (

                    conocimiento_id,

                    0,

                    "rechazado",

                    razon,

                    self.ahora()

                )

            )

            self.db.commit()

            return {

                "estado": "rechazado"

            }

    def recordar(self, tema, limite=20):

        with self.lock:

            resultados = self.db.execute(

                """

                SELECT *

                FROM conocimientos

                WHERE tema LIKE ?

                AND estado = 'verificado'

                ORDER BY confianza DESC

                LIMIT ?

                """,

                (

                    f"%{tema}%",

                    limite

                )

            ).fetchall()

        return [

            dict(fila)

            for fila in resultados

        ]

    def buscar(self, texto, limite=20):

        termino = f"%{texto}%"

        with self.lock:

            resultados = self.db.execute(

                """

                SELECT *

                FROM conocimientos

                WHERE tema LIKE ?

                OR afirmacion LIKE ?

                OR contenido LIKE ?

                ORDER BY fecha_actualizacion DESC

                LIMIT ?

                """,

                (

                    termino,

                    termino,

                    termino,

                    limite

                )

            ).fetchall()

        return [

            dict(fila)

            for fila in resultados

        ]

    def pendientes(self):

        with self.lock:

            resultados = self.db.execute(

                """

                SELECT *

                FROM conocimientos

                WHERE estado IN (

                    'pendiente',

                    'controvertido'

                )

                ORDER BY fecha_creacion DESC

                """

            ).fetchall()

        return [

            dict(fila)

            for fila in resultados

        ]

    def obtener_evidencias(self, conocimiento_id):

        with self.lock:

            resultados = self.db.execute(

                """

                SELECT *

                FROM evidencias

                WHERE conocimiento_id = ?

                ORDER BY fecha DESC

                """,

                (conocimiento_id,)

            ).fetchall()

        return [

            dict(fila)

            for fila in resultados

        ]

    def historial(self, conocimiento_id):

        with self.lock:

            resultados = self.db.execute(

                """

                SELECT *

                FROM evaluaciones

                WHERE conocimiento_id = ?

                ORDER BY fecha DESC

                """,

                (conocimiento_id,)

            ).fetchall()

        return [

            dict(fila)

            for fila in resultados

        ]

    def estadisticas(self):

        with self.lock:

            conocimientos = self.db.execute(

                """

                SELECT estado, COUNT(*) AS total

                FROM conocimientos

                GROUP BY estado

                """

            ).fetchall()

            evidencias = self.db.execute(

                """

                SELECT COUNT(*) AS total

                FROM evidencias

                """

            ).fetchone()

            evaluaciones = self.db.execute(

                """

                SELECT COUNT(*) AS total

                FROM evaluaciones

                """

            ).fetchone()

        return {

            "version": self.VERSION,

            "conocimientos": {

                fila["estado"]: fila["total"]

                for fila in conocimientos

            },

            "total_evidencias": evidencias["total"],

            "total_evaluaciones": evaluaciones["total"]

        }

    def cerrar(self):

        with self.lock:

            self.db.close()
