from fastapi import FastAPI, HTTPException

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from main import NemesisSistema
from buscador_documental import BuscadorDocumental
app = FastAPI(

    title="NÉMESIS AI",

    description="Sistema de investigación crítica",

    version="0.2.0"

)

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"],

)

nemesis = NemesisSistema()
buscador = BuscadorDocumental()
class Pregunta(BaseModel):

    pregunta: str

    fuentes: list[str] = []

@app.get("/")

def inicio():

    return {

        "nombre": "NÉMESIS AI",

        "estado": "Servidor conectado"

    }

@app.get("/salud")

def salud():

    return {"estado": "correcto"}
@app.post("/buscar-documentos")

def buscar_documentos(datos: Pregunta):

    try:

        return buscador.buscar(datos.pregunta)

    except ValueError as error:

        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:

        raise HTTPException(status_code=500, detail=str(error))
@app.post("/investigar")

def investigar(datos: Pregunta):

    try:

        resultado = nemesis.investigar(

            datos.pregunta,

            datos.fuentes

        )

        return resultado

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=str(error)

        )
