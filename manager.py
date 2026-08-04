"""
Gestor de base de datos JSON para V1 Sistemas.
Maneja lectura/escritura segura con bloqueo de archivos para evitar corrupción.
"""

import asyncio
import json
import os
import tempfile
import logging
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

# Directorio base donde se guardan los archivos JSON
RUTA_DATOS = Path(__file__).parent.parent / "data"


class JSONDatabase:
    """
    Clase singleton que gestiona archivos JSON como base de datos.
    Implementa escritura atómica para evitar corrupción de datos.
    """

    _instancia = None
    _locks: dict[str, asyncio.Lock] = {}

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            RUTA_DATOS.mkdir(parents=True, exist_ok=True)
        return cls._instancia

    def _ruta(self, archivo: str) -> Path:
        """Devuelve la ruta completa del archivo de datos."""
        return RUTA_DATOS / archivo

    def _lock(self, archivo: str) -> asyncio.Lock:
        """Devuelve (o crea) el lock asociado a un archivo."""
        if archivo not in self._locks:
            self._locks[archivo] = asyncio.Lock()
        return self._locks[archivo]

    async def leer(self, archivo: str, default: Any = None) -> Any:
        """
        Lee un archivo JSON de forma asíncrona y thread-safe.
        Devuelve `default` si el archivo no existe o está corrupto.
        """
        async with self._lock(archivo):
            ruta = self._ruta(archivo)
            if not ruta.exists():
                return default if default is not None else {}
            try:
                loop = asyncio.get_event_loop()
                contenido = await loop.run_in_executor(None, ruta.read_text, "utf-8")
                return json.loads(contenido)
            except (json.JSONDecodeError, OSError) as e:
                log.error(f"[DB] Error al leer '{archivo}': {e}")
                return default if default is not None else {}

    async def guardar(self, archivo: str, datos: Any) -> bool:
        """
        Guarda datos en un archivo JSON de forma atómica.
        Escribe en un archivo temporal y luego lo mueve al destino
        para evitar corrupción si el proceso se interrumpe.
        """
        async with self._lock(archivo):
            ruta = self._ruta(archivo)
            try:
                loop = asyncio.get_event_loop()
                serializado = json.dumps(datos, ensure_ascii=False, indent=2)

                # Escritura atómica: temporal → rename
                def _escribir():
                    directorio = ruta.parent
                    with tempfile.NamedTemporaryFile(
                        mode="w",
                        encoding="utf-8",
                        dir=directorio,
                        delete=False,
                        suffix=".tmp",
                    ) as tmp:
                        tmp.write(serializado)
                        tmp_path = tmp.name
                    os.replace(tmp_path, ruta)

                await loop.run_in_executor(None, _escribir)
                return True
            except OSError as e:
                log.error(f"[DB] Error al guardar '{archivo}': {e}")
                return False

    async def obtener(self, archivo: str, clave: str, default: Any = None) -> Any:
        """Obtiene un valor específico de un archivo JSON."""
        datos = await self.leer(archivo)
        return datos.get(str(clave), default)

    async def establecer(self, archivo: str, clave: str, valor: Any) -> bool:
        """Establece un valor en un archivo JSON sin sobreescribir otros campos."""
        async with self._lock(archivo):
            ruta = self._ruta(archivo)
            try:
                if ruta.exists():
                    contenido = json.loads(ruta.read_text("utf-8"))
                else:
                    contenido = {}
                contenido[str(clave)] = valor
                serializado = json.dumps(contenido, ensure_ascii=False, indent=2)

                def _escribir():
                    with tempfile.NamedTemporaryFile(
                        mode="w",
                        encoding="utf-8",
                        dir=ruta.parent,
                        delete=False,
                        suffix=".tmp",
                    ) as tmp:
                        tmp.write(serializado)
                        tmp_path = tmp.name
                    os.replace(tmp_path, ruta)

                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, _escribir)
                return True
            except (json.JSONDecodeError, OSError) as e:
                log.error(f"[DB] Error en establecer '{archivo}[{clave}]': {e}")
                return False

    async def eliminar_clave(self, archivo: str, clave: str) -> bool:
        """Elimina una clave de un archivo JSON."""
        datos = await self.leer(archivo)
        if str(clave) in datos:
            del datos[str(clave)]
            return await self.guardar(archivo, datos)
        return False


# Instancia global accesible desde cualquier módulo
db = JSONDatabase()
