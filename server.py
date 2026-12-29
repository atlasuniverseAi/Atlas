# ============================================================

# NÉMESIS AI — SERVIDOR CENTRAL

# Versión 2.0.0

# API de investigación, biblioteca y evolución controlada

# ============================================================

from __future__ import annotations

import logging

import os

import secrets

import threading

from contextlib import asynccontextmanager

from datetime import datetime, timezone

from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field

from main import NemesisSistema

from buscador_documental_v3 import BuscadorDocumentalV3 as BuscadorDocumental

from identidad import obtener_identidad

from motor_evolucion import MotorAutoEvolucion

from biblioteca_conocimiento import BibliotecaConocimiento

# ============================================================

# CONFIGURACIÓN

# ============================================================

VERSION = "2.0.0"

NOMBRE = "NÉMESIS AI"

logging.basicConfig(

    level=os.getenv("NEMESIS_LOG_LEVEL", "INFO").upper(),

    format="%(asctime)s | NEMESIS | %(levelname)s | %(message)s",

)

logger = logging.getLogger("NEMESIS")

nemesis = None

buscador = None

evolucion = None

biblioteca = None

_biblioteca_lock = threading.RLock()

def fecha_utc():

    return datetime.now(timezone.utc).isoformat()

def inicializar(nombre, constructor):

    try:

        instancia = constructor()

        logger.info(

            "Componente inicializado: %s",

            nombre

        )

        return instancia

    except Exception:

        logger.exception(

            "Error inicializando: %s",

            nombre

        )

        return None

# ============================================================

# CICLO DE VIDA

# ============================================================

@asynccontextmanager

async def lifespan(app: FastAPI):

    global nemesis

    global buscador

    global evolucion

    global biblioteca

    logger.info(

        "Iniciando NÉMESIS AI %s",

        VERSION

    )

    nemesis = inicializar(

        "investigación",

        NemesisSistema

    )

    buscador = inicializar(

        "búsqueda documental",

        BuscadorDocumental

    )

    evolucion = inicializar(

        "autoevolución",

        MotorAutoEvolucion

    )

    biblioteca = inicializar(

        "biblioteca",

        BibliotecaConocimiento

    )

    logger.info(

        "Inicialización terminada"

    )

    try:

        yield

    finally:

        if nemesis is not None:

            cerrar = getattr(

                nemesis,

                "cerrar",

                None

            )

            if callable(cerrar):

                try:

                    cerrar()

                except Exception:

                    logger.exception(

                        "Error cerrando investigación"

                    )

        logger.info(

            "NÉMESIS AI detenido"

        )

# ============================================================

# APLICACIÓN

# ============================================================

app = FastAPI(

    title=NOMBRE,

    description=(

        "Sistema de investigación crítica, "

        "biblioteca de conocimiento y "

        "evolución controlada."

    ),

    version=VERSION,

    lifespan=lifespan

)

# ============================================================

# CORS

# ============================================================

origenes = [

    origen.strip()

    for origen in os.getenv(

        "NEMESIS_CORS_ORIGINS",

        "*"

    ).split(",")

    if origen.strip()

]

app.add_middleware(

    CORSMiddleware,

    allow_origins=origenes or ["*"],

    allow_credentials=False,

    allow_methods=["GET", "POST"],

    allow_headers=[

        "Content-Type",

        "X-Admin-Token"

    ]

)

# ============================================================

# MODELOS

# ============================================================

class Pregunta(BaseModel):

    pregunta: str = Field(

        min_length=3,

        max_length=2000

    )

    fuentes: list[str] = Field(

        default_factory=list,

        max_length=30

    )

class PropuestaEvolucion(BaseModel):

    nombre_archivo: str = Field(

        min_length=1,

        max_length=100

    )

    codigo: str = Field(

        min_length=1,

        max_length=100000

    )

    motivo: str = Field(

        min_length=5,

        max_length=1000

    )

class NuevaInvestigacion(BaseModel):

    titulo: str = Field(

        min_length=3,

        max_length=200

    )

    pregunta: str = Field(

        min_length=3,

        max_length=2000

    )

    categoria: str = Field(

        default="HIPOTESIS",

        max_length=30

    )

class NuevaEvidencia(BaseModel):

    descripcion: str = Field(

        min_length=3,

        max_length=5000

    )

    fuente: str = Field(

        min_length=1,

        max_length=2000

    )

    valoracion: str = Field(

        default="NEUTRAL",

        max_length=20

    )

# ============================================================

# UTILIDADES

# ============================================================

def estado_componentes():

    return {

        "investigacion": nemesis is not None,

        "documentacion": buscador is not None,

        "autoevolucion": evolucion is not None,

        "biblioteca": biblioteca is not None

    }

def exigir_motor(motor, nombre="Motor"):

    if motor is None:

        raise HTTPException(

            status_code=503,

            detail=f"{nombre} no disponible"

        )

    return motor

def obtener_token_administrador():

    """

    Obtiene el token administrativo desde:

    1. Variable de entorno.

    2. Archivo secreto de Render.

    """

    token = os.getenv("NEMESIS_ADMIN_TOKEN", "").strip()

    if token:

        return token

    archivo = os.getenv(

        "NEMESIS_ADMIN_TOKEN_FILE",

        "/etc/secrets/nemesis_admin_token"

    )

    try:

        if os.path.isfile(archivo):

            with open(archivo, "r", encoding="utf-8") as f:

                token = f.read().strip()

            if token:

                return token

    except OSError:

        logger.exception(

            "No se pudo leer el archivo secreto administrativo"

        )

    return None

def verificar_administrador(token):

    token_real = obtener_token_administrador()

    if not token_real:

        logger.error(

            "Autenticación administrativa sin configurar"

        )

        raise HTTPException(

            status_code=503,

            detail="Autenticación administrativa no configurada"

        )

    if not token or not secrets.compare_digest(

        token,

        token_real

    ):

        raise HTTPException(

            status_code=401,

            detail="Autorización no válida"

        )

    token_real = os.getenv(

        "NEMESIS_ADMIN_TOKEN"

    )

    if not token_real:

        raise HTTPException(

            status_code=503,

            detail="Control administrativo no configurado"

        )

    if not token or not secrets.compare_digest(

        token,

        token_real

    ):

        raise HTTPException(

            status_code=401,

            detail="Autorización no válida"

        )

# ============================================================

# ESTADO GENERAL

# ============================================================
# ============================================================

# AUTODIAGNÓSTICO DEL CEREBRO

# ============================================================

@app.get("/autodiagnostico", tags=["Sistema"])

def autodiagnostico():

    motor = exigir_motor(

        nemesis,

        "Motor de investigación"

    )

    diagnostico = getattr(

        motor,

        "autodiagnostico",

        None

    )

    if not callable(diagnostico):

        raise HTTPException(

            status_code=501,

            detail="El autodiagnóstico no está disponible"

        )

    try:

        resultado = diagnostico()

        logger.info(

            "Autodiagnóstico ejecutado correctamente"

        )

        return resultado

    except Exception:

        logger.exception(

            "Error durante el autodiagnóstico"

        )

        raise HTTPException(

            status_code=500,

            detail="Error durante el autodiagnóstico"

        )
@app.get("/", tags=["Sistema"])

def inicio():

    motores = estado_componentes()

    return {

        "nombre": NOMBRE,

        "version_api": VERSION,

        "estado": (

            "OPERATIVO"

            if motores["investigacion"]

            else "DEGRADADO"

        ),

        "motores": motores,

        "fecha": fecha_utc()

    }

@app.get("/salud", tags=["Sistema"])

def salud():

    motores = estado_componentes()

    esenciales = (

        motores["investigacion"]

        and motores["biblioteca"]

        and motores["autoevolucion"]

    )

    return {

        "estado": (

            "correcto"

            if esenciales

            else "degradado"

        ),

        "motores": motores,

        "version": VERSION,

        "fecha": fecha_utc(),

        "nota": (

            "La búsqueda documental puede requerir "

            "configuración externa de OpenAlex."

        )

    }

@app.get("/sistema", tags=["Sistema"])

def estado_sistema():

    return {

        "nombre": NOMBRE,

        "version": VERSION,

        "motores": estado_componentes(),

        "fecha": fecha_utc(),

        "persistencia_biblioteca": (

            "Archivo local. En Render Free no debe "

            "considerarse almacenamiento duradero."

        )

    }

@app.get("/identidad", tags=["Sistema"])

def identidad():

    try:

        return obtener_identidad()

    except Exception:

        logger.exception(

            "Error consultando identidad"

        )

        raise HTTPException(

            status_code=500,

            detail="Error consultando identidad"

        )

# ============================================================

# MOTOR DE INVESTIGACIÓN

# ============================================================

@app.post("/investigar", tags=["Investigación"])

def investigar(datos: Pregunta):

    motor = exigir_motor(

        nemesis,

        "Motor de investigación"

    )

    try:

        resultado = motor.investigar(

            datos.pregunta,

            datos.fuentes

        )

        logger.info(

            "Investigación completada"

        )

        return resultado

    except (ValueError, TypeError) as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(

            "Error durante la investigación"

        )

        raise HTTPException(

            status_code=500,

            detail="Error durante la investigación"

        )

# ============================================================

# BÚSQUEDA DOCUMENTAL

# ============================================================

@app.post("/buscar-documentos", tags=["Investigación"])

def buscar_documentos(datos: Pregunta):

    motor = exigir_motor(

        buscador,

        "Buscador documental"

    )

    try:

        resultado = motor.buscar(

            datos.pregunta

        )

        logger.info(

            "Búsqueda documental completada"

        )

        return resultado

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(

            "Error en búsqueda documental"

        )

        raise HTTPException(

            status_code=502,

            detail="Error en búsqueda documental"

        )

# ============================================================

# BIBLIOTECA DE CONOCIMIENTO

# ============================================================

@app.get(

    "/biblioteca/investigaciones",

    tags=["Biblioteca"]

)

def listar_investigaciones():

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            registros = motor.listar()

        return {

            "total": len(registros),

            "investigaciones": registros

        }

    except Exception:

        logger.exception(

            "Error leyendo biblioteca"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo leer la biblioteca"

        )

@app.post(

    "/biblioteca/investigaciones",

    tags=["Biblioteca"]

)

def crear_investigacion(

    datos: NuevaInvestigacion,

    x_admin_token: str | None = Header(

        default=None,

        alias="X-Admin-Token"

    )

):

    verificar_administrador(

        x_admin_token

    )

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            registro = motor.crear_investigacion(

                datos.titulo,

                datos.pregunta,

                datos.categoria.upper()

            )

        logger.info(

            "Investigación añadida: %s",

            registro["id"]

        )

        return {

            "estado": "guardada",

            "investigacion": registro

        }

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(

            "Error creando investigación"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo guardar la investigación"

        )

@app.get(

    "/biblioteca/buscar",

    tags=["Biblioteca"]

)

def buscar_investigaciones(

    q: str = Query(

        min_length=1,

        max_length=200

    )

):

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            resultados = motor.buscar(q)

        return {

            "consulta": q,

            "total": len(resultados),

            "resultados": resultados

        }

    except Exception:

        logger.exception(

            "Error buscando en biblioteca"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo realizar la búsqueda"

        )

@app.get(

    "/biblioteca/investigaciones/{investigacion_id}",

    tags=["Biblioteca"]

)

def consultar_investigacion(

    investigacion_id: str

):

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            registro = motor.consultar(

                investigacion_id

            )

        if registro is None:

            raise HTTPException(

                status_code=404,

                detail="Investigación no encontrada"

            )

        return registro

    except HTTPException:

        raise

    except Exception:

        logger.exception(

            "Error consultando investigación"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo consultar la investigación"

        )

@app.post(

    "/biblioteca/investigaciones/{investigacion_id}/evidencias",

    tags=["Biblioteca"]

)

def anadir_evidencia(

    investigacion_id: str,

    datos: NuevaEvidencia,

    x_admin_token: str | None = Header(

        default=None,

        alias="X-Admin-Token"

    )

):

    verificar_administrador(

        x_admin_token

    )

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            evidencia = motor.añadir_evidencia(

                investigacion_id,

                datos.descripcion,

                datos.fuente,

                datos.valoracion.upper()

            )

        return {

            "estado": "evidencia_guardada",

            "evidencia": evidencia

        }

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(

            "Error añadiendo evidencia"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo guardar la evidencia"

        )

@app.get(

    "/biblioteca/integridad",

    tags=["Biblioteca"]

)

def verificar_biblioteca():

    motor = exigir_motor(

        biblioteca,

        "Biblioteca de conocimiento"

    )

    try:

        with _biblioteca_lock:

            return motor.verificar_integridad()

    except Exception:

        logger.exception(

            "Error verificando integridad"

        )

        raise HTTPException(

            status_code=500,

            detail="No se pudo verificar la biblioteca"

        )

# ============================================================

# AUTOEVOLUCIÓN CONTROLADA

# ============================================================

@app.get(

    "/evolucion/analizar",

    tags=["Evolución"]

)

def analizar_evolucion():

    motor = exigir_motor(

        evolucion,

        "Motor de autoevolución"

    )

    try:

        resultado = motor.analizar_proyecto()

        logger.info(

            "Auditoría estática completada"

        )

        return resultado

    except Exception:

        logger.exception(

            "Error durante la auditoría"

        )

        raise HTTPException(

            status_code=500,

            detail="Error durante la auditoría"

        )

@app.post(

    "/evolucion/proponer",

    tags=["Evolución"]

)

def proponer_evolucion(

    datos: PropuestaEvolucion,

    x_admin_token: str | None = Header(

        default=None,

        alias="X-Admin-Token"

    )

):

    verificar_administrador(

        x_admin_token

    )

    motor = exigir_motor(

        evolucion,

        "Motor de autoevolución"

    )

    try:

        resultado = motor.proponer_cambio(

            datos.nombre_archivo,

            datos.codigo,

            datos.motivo

        )

        logger.info(

            "Propuesta de evolución registrada"

        )

        return resultado

    except (ValueError, SyntaxError) as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(

            "Error creando propuesta"

        )

        raise HTTPException(

            status_code=500,

            detail="Error creando propuesta"

        )

# ============================================================

# FIN DEL SERVIDOR

# ============================================================
