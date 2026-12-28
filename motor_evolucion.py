"""Motor de autoevolución controlada de NÉMESIS AI.

Analiza el código, registra hallazgos y conserva propuestas versionadas.
No ejecuta propuestas ni modifica archivos de producción automáticamente.
Compatible con la API existente: analizar_proyecto() y proponer_cambio().
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class MotorAutoEvolucion:
    VERSION = "2.0.0"
    MOTOR = "NÉMESIS EVOLUTION ENGINE"
    MAX_ARCHIVOS = 500
    MAX_BYTES_ARCHIVO = 1_000_000
    MAX_BYTES_PROPUESTA = 500_000
    EXTENSIONES = {".py"}
    EXCLUIR = {
        ".git", ".venv", "venv", "__pycache__", "evolution_staging",
        ".pytest_cache", ".mypy_cache", "site-packages", "node_modules"
    }
    IMPORTS_SENSIBLES = {
        "subprocess", "socket", "ctypes", "pickle", "marshal", "pty"
    }
    LLAMADAS_SENSIBLES = {
        "eval", "exec", "compile", "__import__", "system", "popen",
        "remove", "unlink", "rmdir", "rmtree", "chmod", "chown"
    }

    def __init__(self, directorio: str | Path | None = None):
        self.raiz = Path(directorio or Path(__file__).resolve().parent).resolve()
        if not self.raiz.exists() or not self.raiz.is_dir():
            raise ValueError("El directorio del proyecto no existe o no es válido")
        self.zona_pruebas = self.raiz / "evolution_staging"
        self.zona_pruebas.mkdir(parents=True, exist_ok=True)
        self.archivo_registro = self.zona_pruebas / "registro_propuestas.json"
        self._lock = threading.RLock()

    @staticmethod
    def _ahora() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _hash(texto: str) -> str:
        return hashlib.sha256(texto.encode("utf-8")).hexdigest()

    @staticmethod
    def _limitar_texto(valor: Any, maximo: int = 4000) -> str:
        return str(valor or "").strip()[:maximo]

    def _archivos_python(self) -> list[Path]:
        encontrados: list[Path] = []
        for actual, directorios, nombres in os.walk(self.raiz, followlinks=False):
            directorios[:] = [d for d in directorios if d not in self.EXCLUIR]
            base = Path(actual)
            for nombre in nombres:
                ruta = base / nombre
                if ruta.suffix == ".py" and not ruta.is_symlink():
                    try:
                        ruta.resolve().relative_to(self.raiz)
                        encontrados.append(ruta)
                    except (ValueError, OSError):
                        continue
                if len(encontrados) >= self.MAX_ARCHIVOS:
                    return encontrados
        return sorted(encontrados)

    def _leer_seguro(self, ruta: Path) -> str:
        if ruta.is_symlink():
            raise ValueError("No se permiten enlaces simbólicos")
        ruta.resolve().relative_to(self.raiz)
        if ruta.stat().st_size > self.MAX_BYTES_ARCHIVO:
            raise ValueError("Archivo demasiado grande para el análisis")
        return ruta.read_text(encoding="utf-8")

    def _inspeccionar_ast(self, codigo: str, nombre: str) -> dict[str, Any]:
        resultado: dict[str, Any] = {
            "archivo": nombre, "sintaxis": "CORRECTA", "clases": [],
            "funciones": [], "imports_sensibles": [],
            "llamadas_sensibles": [], "tareas_pendientes": [],
            "lineas": len(codigo.splitlines()), "sha256": self._hash(codigo)
        }
        try:
            arbol = ast.parse(codigo, filename=nombre)
        except SyntaxError as exc:
            resultado["sintaxis"] = "ERROR"
            resultado["error"] = {
                "linea": exc.lineno, "columna": exc.offset,
                "mensaje": exc.msg
            }
            return resultado

        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ClassDef):
                resultado["clases"].append({"nombre": nodo.name, "linea": nodo.lineno})
            elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
                resultado["funciones"].append({"nombre": nodo.name, "linea": nodo.lineno})
            elif isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    raiz_import = alias.name.split(".")[0]
                    if raiz_import in self.IMPORTS_SENSIBLES:
                        resultado["imports_sensibles"].append({
                            "modulo": alias.name, "linea": nodo.lineno
                        })
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                raiz_import = nodo.module.split(".")[0]
                if raiz_import in self.IMPORTS_SENSIBLES:
                    resultado["imports_sensibles"].append({
                        "modulo": nodo.module, "linea": nodo.lineno
                    })
            elif isinstance(nodo, ast.Call):
                nombre_llamada = None
                if isinstance(nodo.func, ast.Name):
                    nombre_llamada = nodo.func.id
                elif isinstance(nodo.func, ast.Attribute):
                    nombre_llamada = nodo.func.attr
                if nombre_llamada in self.LLAMADAS_SENSIBLES:
                    resultado["llamadas_sensibles"].append({
                        "llamada": nombre_llamada, "linea": getattr(nodo, "lineno", None)
                    })
            elif isinstance(nodo, (ast.Expr, ast.Assign, ast.AnnAssign)):
                segmento = ast.get_source_segment(codigo, nodo) or ""
                if re.search(r"\b(TODO|FIXME|XXX)\b", segmento, re.IGNORECASE):
                    resultado["tareas_pendientes"].append({
                        "linea": getattr(nodo, "lineno", None),
                        "marca": next((m for m in ("TODO", "FIXME", "XXX") if m in segmento.upper()), "PENDIENTE")
                    })
        return resultado

    def analizar_proyecto(self) -> dict[str, Any]:
        """Auditoría estática; no importa ni ejecuta los módulos analizados."""
        archivos = self._archivos_python()
        informes, errores_lectura = [], []
        for ruta in archivos:
            try:
                codigo = self._leer_seguro(ruta)
                informes.append(self._inspeccionar_ast(codigo, str(ruta.relative_to(self.raiz))))
            except Exception as exc:
                errores_lectura.append({"archivo": ruta.name, "error": str(exc)[:300]})

        errores_sintaxis = [x for x in informes if x["sintaxis"] == "ERROR"]
        alertas = []
        for informe in informes:
            for clave, nivel, texto in (
                ("imports_sensibles", "ALERTA", "Importación que requiere revisión manual"),
                ("llamadas_sensibles", "ALERTA", "Llamada sensible que requiere revisión manual"),
                ("tareas_pendientes", "INFO", "Marca de tarea pendiente")
            ):
                for hallazgo in informe[clave]:
                    alertas.append({
                        "archivo": informe["archivo"], "nivel": nivel,
                        "tipo": clave, "detalle": texto, **hallazgo
                    })

        return {
            "motor": self.MOTOR, "version": self.VERSION, "fecha": self._ahora(),
            "raiz_analizada": self.raiz.name,
            "archivos_analizados": len(informes),
            "limite_archivos": self.MAX_ARCHIVOS,
            "analisis_truncado": len(archivos) >= self.MAX_ARCHIVOS,
            "errores": [
                {"archivo": x["archivo"], "linea": x.get("error", {}).get("linea"),
                 "error": x.get("error", {}).get("mensaje", "Error de sintaxis")}
                for x in errores_sintaxis
            ] + errores_lectura,
            "alertas": alertas,
            "inventario": informes,
            "resumen": {
                "archivos_correctos": sum(x["sintaxis"] == "CORRECTA" for x in informes),
                "errores_sintaxis": len(errores_sintaxis),
                "clases": sum(len(x["clases"]) for x in informes),
                "funciones": sum(len(x["funciones"]) for x in informes),
                "alertas_revision": len(alertas)
            },
            "limitaciones": [
                "El análisis es estático y no demuestra que el programa funcione correctamente.",
                "Las alertas sensibles son indicios para revisión, no pruebas de vulnerabilidad.",
                "No se ejecuta código del proyecto ni de las propuestas."
            ],
            "estado": "REQUIERE_REVISION" if errores_sintaxis or errores_lectura or alertas else "ANALISIS_ESTATICO_COMPLETADO"
        }

    def _cargar_registro(self) -> list[dict[str, Any]]:
        if not self.archivo_registro.exists():
            return []
        try:
            datos = json.loads(self.archivo_registro.read_text(encoding="utf-8"))
            return datos if isinstance(datos, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def _guardar_registro(self, datos: list[dict[str, Any]]) -> None:
        self.zona_pruebas.mkdir(parents=True, exist_ok=True)
        fd, temporal = tempfile.mkstemp(prefix="registro_", suffix=".tmp", dir=self.zona_pruebas)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
                archivo.flush()
                os.fsync(archivo.fileno())
            os.replace(temporal, self.archivo_registro)
        finally:
            if os.path.exists(temporal):
                os.unlink(temporal)

    def proponer_cambio(self, nombre_archivo: str, codigo: str, motivo: str) -> dict[str, Any]:
        """Guarda una propuesta aislada; nunca sustituye el archivo original."""
        nombre = self._limitar_texto(nombre_archivo, 180)
        contenido = str(codigo or "")
        razon = self._limitar_texto(motivo, 2000)
        if not nombre or Path(nombre).name != nombre or not nombre.endswith(".py"):
            raise ValueError("Nombre de archivo no válido; indica solo el nombre, por ejemplo motor.py")
        if not contenido.strip() or not razon:
            raise ValueError("La propuesta necesita código y un motivo")
        if len(contenido.encode("utf-8")) > self.MAX_BYTES_PROPUESTA:
            raise ValueError("La propuesta supera el tamaño máximo permitido")
        try:
            arbol = ast.parse(contenido, filename=nombre)
            compile(arbol, nombre, "exec")  # Compila, pero no ejecuta.
        except (SyntaxError, ValueError, TypeError) as exc:
            raise ValueError(f"La propuesta no supera la validación sintáctica: {exc}") from exc

        identificador = uuid.uuid4().hex[:12]
        nombre_guardado = f"{Path(nombre).stem}_{identificador}.proposal.py"
        destino = self.zona_pruebas / nombre_guardado
        destino_resuelto = destino.resolve()
        destino_resuelto.relative_to(self.zona_pruebas.resolve())
        with self._lock:
            destino.write_text(contenido, encoding="utf-8")
            registro = self._cargar_registro()
            entrada = {
                "id": identificador, "fecha": self._ahora(),
                "archivo_objetivo": nombre, "archivo_propuesta": nombre_guardado,
                "motivo": razon, "sha256": self._hash(contenido),
                "bytes": len(contenido.encode("utf-8")),
                "estado": "PENDIENTE_REVISION_HUMANA",
                "validacion": "SINTAXIS_Y_COMPILACION_CORRECTAS_NO_EJECUTADA"
            }
            registro.append(entrada)
            self._guardar_registro(registro)
        return {
            "estado": "PROPUESTA_GUARDADA", "id": identificador,
            "archivo": nombre_guardado, "motivo": razon,
            "sintaxis": "CORRECTA", "sha256": entrada["sha256"],
            "aprobacion_humana": "PENDIENTE",
            "produccion_modificada": False,
            "advertencia": "La propuesta no se ha ejecutado ni integrado en producción."
        }

    def listar_propuestas(self, limite: int = 50) -> dict[str, Any]:
        limite = max(1, min(int(limite), 200))
        with self._lock:
            registro = self._cargar_registro()
        return {"total": len(registro), "propuestas": registro[-limite:][::-1]}

    def obtener_propuesta(self, identificador: str) -> dict[str, Any]:
        buscado = self._limitar_texto(identificador, 40)
        with self._lock:
            registro = self._cargar_registro()
        for entrada in registro:
            if entrada.get("id") == buscado:
                ruta = (self.zona_pruebas / entrada["archivo_propuesta"]).resolve()
                ruta.relative_to(self.zona_pruebas.resolve())
                if not ruta.is_file() or ruta.is_symlink():
                    raise FileNotFoundError("No se encuentra el archivo de la propuesta")
                contenido = ruta.read_text(encoding="utf-8")
                return {**entrada, "codigo": contenido}
        raise KeyError("No existe una propuesta con ese identificador")

    def evaluar_propuesta(self, identificador: str) -> dict[str, Any]:
        """Revalida integridad y sintaxis; deliberadamente no ejecuta el código."""
        propuesta = self.obtener_propuesta(identificador)
        codigo = propuesta["codigo"]
        hash_actual = self._hash(codigo)
        if hash_actual != propuesta["sha256"]:
            return {"id": identificador, "estado": "RECHAZADA", "motivo": "El hash no coincide; el archivo pudo alterarse."}
        try:
            arbol = ast.parse(codigo, filename=propuesta["archivo_objetivo"])
            compile(arbol, propuesta["archivo_objetivo"], "exec")
        except (SyntaxError, ValueError, TypeError) as exc:
            return {"id": identificador, "estado": "RECHAZADA", "motivo": str(exc)}
        inspeccion = self._inspeccionar_ast(codigo, propuesta["archivo_objetivo"])
        return {
            "id": identificador, "estado": "VALIDACION_ESTATICA_SUPERADA",
            "hash_verificado": True, "sintaxis": "CORRECTA",
            "clases": len(inspeccion["clases"]),
            "funciones": len(inspeccion["funciones"]),
            "imports_sensibles": inspeccion["imports_sensibles"],
            "llamadas_sensibles": inspeccion["llamadas_sensibles"],
            "ejecutada": False, "integrada": False,
            "siguiente_paso": "Revisión humana y pruebas en un entorno de pruebas independiente."
        }

    def estado_motor(self) -> dict[str, Any]:
        return {
            "motor": self.MOTOR, "version": self.VERSION,
            "directorio_proyecto": self.raiz.name,
            "zona_pruebas": self.zona_pruebas.name,
            "registro_disponible": self.archivo_registro.exists(),
            "ejecucion_automatica": False,
            "modificacion_automatica_produccion": False,
            "aprobacion_humana_obligatoria": True
        }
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
