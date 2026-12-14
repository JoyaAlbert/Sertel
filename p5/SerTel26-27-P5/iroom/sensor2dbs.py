#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Puente entre la API REST de IROOM y la tabla sensors de MySQL."""

import json
import os
from pathlib import Path
import runpy
import time

import mysql.connector
import urllib3


type_sensor = ['temperature', 'humidity', 'light', 'sound', 'motion']
colors = ['red', 'green', 'blue']
# None permite registrar también una primera lectura igual a cero.
last_value = [None] * 8
server = os.environ.get('IROOM_SERVER', 'http://127.0.0.1:8000').rstrip('/') + '/'
http = urllib3.PoolManager(
    timeout=urllib3.Timeout(connect=2, read=3), retries=False
)
db = None
cursor = None


def latestValue(name):
    cursor.execute(
        'SELECT valor FROM sensors WHERE nombre=%s ORDER BY time DESC LIMIT 1',
        (name,),
    )
    row = cursor.fetchone()
    return int(row[0]) if row else None


def initializeValues():
    """Recupera las últimas lecturas y crea solo los colores que falten."""
    for code, name in enumerate(type_sensor):
        last_value[code] = latestValue(name)
    for code, name in enumerate(colors, start=5):
        if latestValue(name) is None:
            cursor.execute(
                'INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', (name, 20)
            )
        # En cada arranque sincronizamos el LED con los colores guardados.
        last_value[code] = None


def updateSensor(code):
    name = type_sensor[code]
    try:
        response = http.request('GET', server + name)
        if response.status != 200:
            raise ValueError(f'HTTP {response.status}')
        data = json.loads(response.data)
        value = int(data[name])
    except (urllib3.exceptions.HTTPError, ValueError, KeyError, TypeError) as error:
        print(f'Error al leer {name}: {error}')
        return

    if value == last_value[code]:
        return
    try:
        cursor.execute(
            'INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', (name, value)
        )
    except mysql.connector.Error as error:
        print(f'Error al guardar {name}: {error}')
        return
    last_value[code] = value
    print(f'Sensor guardado: {name}={value}')


def controlLightColor():
    for code, name in enumerate(colors, start=5):
        try:
            value = latestValue(name)
            if value is None or value == last_value[code]:
                continue
            if not 0 <= value <= 255:
                raise ValueError(f'{name} fuera del rango 0–255: {value}')
            response = http.request('PUT', server + name + '/' + str(value))
            if response.status != 200:
                raise ValueError(f'HTTP {response.status}')
        except (mysql.connector.Error, urllib3.exceptions.HTTPError,
                ValueError, TypeError) as error:
            print(f'Error al actualizar {name}: {error}')
            continue
        last_value[code] = value
        print(f'Color enviado: {name}={value}')


def main():
    global db, cursor
    config_path = os.environ.get(
        'IROOM_SETTINGS', str(Path(__file__).parent / 'config' / 'iroom.cfg')
    )
    config = runpy.run_path(config_path)
    try:
        # Autocommit hace visibles las nuevas lecturas de otras conexiones
        # y confirma cada INSERT sin mantener una transacción abierta.
        db = mysql.connector.connect(
            host=config['MYSQL_DATABASE_HOST'],
            port=config['MYSQL_DATABASE_PORT'],
            user=config['MYSQL_DATABASE_USER'],
            password=config['MYSQL_DATABASE_PASSWORD'],
            database=config['MYSQL_DATABASE_DB'],
            autocommit=True,
            connection_timeout=5,
        )
        cursor = db.cursor(buffered=True)
        initializeValues()
        print('Puente iniciado: se conserva el historial de sensors.')
        while True:
            for code in range(len(type_sensor)):
                updateSensor(code)
            controlLightColor()
            time.sleep(1)
    except KeyboardInterrupt:
        print('\nPuente detenido.')
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()


if __name__ == '__main__':
    main()
