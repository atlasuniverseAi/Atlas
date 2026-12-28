# =====================================================

# NÉMESIS AI

# ADVANCED CORE SERVER

# Version 1.0

# =====================================================

import os

import logging

import secrets

from datetime import datetime, timezone

from contextlib import asynccontextmanager

from fastapi import (

    FastAPI,

    HTTPException,

    Header

)

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field

from main import NemesisSistema

from buscador_documental import BuscadorDocumental

from identidad import obtener_identidad

from motor_evolucion import MotorAutoEvolucion
from biblioteca_conocimiento import BibliotecaConocimiento
# =====================================================

# CONFIGURACIÓN

# =====================================================

VERSION = "1.0.0"

logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | NEMESIS | %(levelname)s | %(message)s"

)

logger = logging.getLogger("NEMESIS")

# =====================================================

# INICIALIZACIÓN

# =====================================================
nemesis = None

buscador = None

evolucion = None

biblioteca = None
@asynccontextmanager

async def lifespan(app: FastAPI):

    global nemesis, buscador, evolucion
biblioteca = BibliotecaConocimiento()

logger.info("Biblioteca de conocimiento inicializada")
    logger.info("Iniciando NÉMESIS AI")

    nemesis = NemesisSistema()

    buscador = BuscadorDocumental()

    evolucion = MotorAutoEvolucion()
biblioteca = BibliotecaConocimiento()

logger.info("Biblioteca de conocimiento inicializada")
    logger.info("Motores inicializados")

    yield

    logger.info("NÉMESIS AI detenido")

app = FastAPI(

    title="NÉMESIS AI",

    description="Sistema de investigación crítica y evolución controlada",

    version=VERSION,

    lifespan=lifespan

)

# =====================================================

# SEGURIDAD Y CORS

# =====================================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=False,

    allow_methods=["GET", "POST"],

    allow_headers=["Content-Type", "X-Admin-Token"]

)

# =====================================================

# MODELOS DE DATOS

# =====================================================

class Pregunta(BaseModel):

    pregunta: str = Field(

        min_length=3,

        max_length=2000

    )

    fuentes: list[str] = Field(

        default_factory=list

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

# =====================================================

# UTILIDADES

# =====================================================

def comprobar_motores():

    return {

        "investigacion": nemesis is not None,

        "documentacion": buscador is not None,

        "autoevolucion": evolucion is not None

    }

def exigir_motor(motor):

    if motor is None:

        raise HTTPException(

            status_code=503,

            detail="Motor no disponible"

        )

    return motor

def verificar_administrador(token):

    token_real = os.getenv("NEMESIS_ADMIN_TOKEN")

    if not token_real:

        raise HTTPException(

            status_code=503,

            detail="Control administrativo no configurado"

        )

    if (

        not token

        or not secrets.compare_digest(

            token,

            token_real

        )

    ):

        raise HTTPException(

            status_code=401,

            detail="Autorización no válida"

        )

# =====================================================

# INICIO

# =====================================================

@app.get("/")

def inicio():

    return {

        "nombre": "NÉMESIS AI",

        "version": VERSION,

        "estado": "OPERATIVO",

        "fecha": datetime.now(

            timezone.utc

        ).isoformat()

    }

# =====================================================

# SALUD DEL SISTEMA

# =====================================================

@app.get("/salud")

def salud():

    motores = comprobar_motores()

    operativo = all(motores.values())

    return {

        "estado": (

            "correcto"

            if operativo

            else "degradado"

        ),

        "motores": motores,

        "version": VERSION

    }

# =====================================================

# IDENTIDAD FUNDACIONAL

# =====================================================

@app.get("/identidad")

def identidad():

    try:

        return obtener_identidad()

    except Exception:

        logger.exception("Error consultando identidad")

        raise HTTPException(

            status_code=500,

            detail="Error consultando identidad"

        )

# =====================================================

# ESTADO DE LOS MOTORES

# =====================================================

@app.get("/sistema")

def estado_sistema():

    return {

        "nombre": "NÉMESIS AI",

        "version": VERSION,

        "motores": comprobar_motores(),

        "fecha": datetime.now(

            timezone.utc

        ).isoformat()

    }

# =====================================================

# AUDITORÍA INTERNA

# =====================================================

@app.get("/evolucion/analizar")

def analizar_evolucion():

    motor = exigir_motor(evolucion)

    try:

        resultado = motor.analizar_proyecto()

        logger.info("Auditoría completada")

        return resultado

    except Exception:

        logger.exception("Error en auditoría")

        raise HTTPException(

            status_code=500,

            detail="Error durante la auditoría"

        )

# =====================================================

# PROPUESTAS DE EVOLUCIÓN

# =====================================================

@app.post("/evolucion/proponer")

def proponer_evolucion(

    datos: PropuestaEvolucion,

    x_admin_token: str | None = Header(

        default=None,

        alias="X-Admin-Token"

    )

):

    verificar_administrador(x_admin_token)

    motor = exigir_motor(evolucion)

    try:

        resultado = motor.proponer_cambio(

            datos.nombre_archivo,

            datos.codigo,

            datos.motivo

        )

        logger.info(

            "Nueva propuesta de evolución registrada"

        )

        return resultado

    except (ValueError, SyntaxError) as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception("Error creando propuesta")

        raise HTTPException(

            status_code=500,

            detail="Error creando propuesta"

        )

# =====================================================

# BÚSQUEDA DOCUMENTAL

# =====================================================

@app.post("/buscar-documentos")

def buscar_documentos(datos: Pregunta):

    motor = exigir_motor(buscador)

    try:

        resultado = motor.buscar(

            datos.pregunta

        )

        logger.info("Búsqueda documental completada")

        return resultado

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception("Error documental")

        raise HTTPException(

            status_code=500,

            detail="Error en búsqueda documental"

        )

# =====================================================

# MOTOR DE INVESTIGACIÓN

# =====================================================

@app.post("/investigar")

def investigar(datos: Pregunta):

    motor = exigir_motor(nemesis)

    try:

        resultado = motor.investigar(

            datos.pregunta,

            datos.fuentes

        )

        logger.info("Investigación completada")

        return resultado

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception("Error de investigación")

        raise HTTPException(

            status_code=500,

            detail="Error durante la investigación"

        )

# =====================================================

# FIN DEL SISTEMA

# =====================================================
