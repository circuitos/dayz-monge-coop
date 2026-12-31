"""Empaqueta y prepara el complemento servidor de neutralidad entre IA."""
import hashlib
import os
from pathlib import Path
import shutil
import struct
from datetime import datetime

MOD_PREFIX = 'MongeCoop_ExpansionNeutrality'
MOD_FILE = 'MongeCoop_ExpansionNeutrality.pbo'
SOURCE_FILES = ('config.cpp', 'scripts/4_World/MongeCoop_ExpansionNeutrality.c')


def empaquetar(base):
    source = Path(base) / 'ServidorMod'
    files = {}
    for name in SOURCE_FILES:
        path = source / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('Falta el archivo del complemento de IA: ' + name)
        files[name.replace('/', '\\')] = path.read_bytes()

    header = bytearray(b'\0' + struct.pack('<IIIII', 0x56657273, 0, 0, 0, 0))
    header.extend(b'prefix\0' + MOD_PREFIX.encode('ascii') + b'\0\0')
    payload = bytearray()
    for name, data in sorted(files.items(), key=lambda item: (item[0].lower() != 'config.cpp', item[0].lower())):
        encoded = name.encode('ascii')
        header.extend(encoded + b'\0' + struct.pack('<IIIII', 0, len(data), 0, 0, len(data)))
        payload.extend(data)
    header.extend(b'\0' + struct.pack('<IIIII', 0, 0, 0, 0, 0))
    body = bytes(header + payload)
    return body + b'\0' + hashlib.sha1(body).digest()


def instalar(base, destino):
    destino = Path(destino)
    addons = destino / 'Addons'
    addons.mkdir(parents=True, exist_ok=True)
    pbo = addons / MOD_FILE
    data = empaquetar(base)
    if pbo.is_file() and pbo.read_bytes() == data:
        return destino
    if pbo.exists():
        copias = destino / 'Copias'
        copias.mkdir(exist_ok=True)
        marca = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        shutil.copy2(pbo, copias / (MOD_FILE + '.' + marca + '.bak'))
    temporal = pbo.with_suffix('.pbo.nuevo')
    temporal.write_bytes(data)
    os.replace(temporal, pbo)
    return destino
