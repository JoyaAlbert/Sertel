#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, url_for, session, render_template, Response, request, flash, redirect, stream_with_context, jsonify
from flaskext.mysql import MySQL
from pymysql.err import IntegrityError
from urllib.parse import urlsplit
import json
import time

app = Flask(__name__)
app.config.from_envvar('IROOM_SETTINGS')
mysql = MySQL()
mysql.init_app(app)


def event_sensor():
    # Nombre en MySQL y nombre del indicador en la página.
    sensores = {
        'temperature': 'temperatura',
        'humidity': 'humedad',
        'light': 'luz',
        'sound': 'sonido',
        'motion': 'movimiento'
    }
    ultimos = {}  # Cada navegador recuerda sus propios valores.
    while True:
        conn = mysql.connect()
        cursor = conn.cursor()
        try:
            for nombre, tipo in sensores.items():
                cursor.execute(
                    'SELECT valor FROM sensors WHERE nombre=%s ORDER BY time DESC LIMIT 1',
                    (nombre,)
                )
                fila = cursor.fetchone()
                if fila is not None and fila[0] != ultimos.get(nombre):
                    ultimos[nombre] = fila[0]
                    dato = {'tipo': tipo, 'valor': fila[0]}
                    yield 'data: ' + json.dumps(dato) + '\n\n'
        finally:
            cursor.close()
            conn.close()
        time.sleep(1)


@app.route('/update_sensor')
def sse_request():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return Response(stream_with_context(event_sensor()), mimetype='text/event-stream')


@app.route('/')
def main():
    return render_template('index.html')


@app.route('/sensors')
def sensors():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('sensors.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form.get('username') != app.config['USERNAME']:
            error = 'Usuario o contraseña incorrectos'
        elif request.form.get('password') != app.config['PASSWORD']:
            error = 'Usuario o contraseña incorrectos'
        else:
            session['logged_in'] = True
            flash('Has entrado en la sesion')
            return redirect(url_for('sensors'))
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Has salido de la sesion')
    return redirect(url_for('main'))


@app.route('/iluminacion')
def iluminacion():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('iluminacion.html')


@app.route('/setcolor', methods=['GET'])
def setcolor():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    color = request.args.get('color', '')
    if len(color) != 7 or color[0] != '#':
        return 'Color incorrecto', 400
    for letra in color[1:]:
        if letra not in '0123456789abcdefABCDEF':
            return 'Color incorrecto', 400
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)

    conn = mysql.connect()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', ('red', red))
        cursor.execute('INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', ('green', green))
        cursor.execute('INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', ('blue', blue))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    return jsonify(color=color)


@app.route('/URL/<codigo>')
def recortar_url(codigo):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    conn = mysql.connect()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT url FROM urls WHERE codigo=%s', (codigo,))
        fila = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()
    if fila is None:
        return redirect(url_for('main'))
    return redirect(fila[0])


@app.route('/urls', methods=['GET', 'POST'])
def urls():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    error = None
    codigo = request.form.get('codigo', '').strip()
    url = request.form.get('url', '').strip()
    if request.method == 'POST':
        if not codigo.isascii() or not codigo.isalnum() or len(codigo) > 30:
            error = 'El código debe tener entre 1 y 30 letras o números, sin espacios.'
        else:
            try:
                destino = urlsplit(url)
                if destino.scheme not in ('http', 'https') or not destino.hostname or len(url) > 2048:
                    error = 'Introduce una dirección completa que empiece por http:// o https://.'
            except ValueError:
                error = 'La dirección no es válida.'
        if error is None:
            conn = mysql.connect()
            cursor = conn.cursor()
            try:
                cursor.execute('INSERT INTO urls(codigo, url) VALUES (%s, %s)', (codigo, url))
                conn.commit()
            except IntegrityError:
                error = 'Ese código ya existe. Elige otro.'
            finally:
                cursor.close()
                conn.close()
            if error is None:
                flash('Enlace guardado')
                return redirect(url_for('urls'))
    conn = mysql.connect()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT codigo, url FROM urls ORDER BY codigo')
        enlaces = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    return render_template('urls.html', enlaces=enlaces, error=error, codigo=codigo, url=url)


@app.route('/historico')
def historico():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    conn = mysql.connect()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT time, valor FROM sensors WHERE nombre='temperature' ORDER BY time DESC LIMIT 20")
        lecturas = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    return render_template('historico.html', lecturas=lecturas)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
