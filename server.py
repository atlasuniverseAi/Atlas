from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

app = FastAPI(

    title="NÉMESIS AI",

    description="Sistema de investigación crítica",

    version="0.1.0"

)

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"],

)

class Pregunta(BaseModel):

    pregunta: str

@app.get("/")

def inicio():

    return {

        "nombre": "NÉMESIS AI",

        "estado": "Servidor preparado"

    }

@app.get("/salud")

def salud():

    return {"estado": "correcto"}

@app.post("/investigar")

def investigar(datos: Pregunta):

    return {

        "pregunta": datos.pregunta,

        "estado": "Motor de investigación pendiente de conexión",

        "mensaje": "NÉMESIS todavía no ha realizado una investigación real."

    }
