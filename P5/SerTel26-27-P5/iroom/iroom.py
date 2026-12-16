#!/usr/bin/python
# -*- coding: utf-8 -*- 

from flask import Flask, url_for, session, render_template, Response, request, flash, redirect, abort, jsonify
from flaskext.mysql import MySQL
import json
import time


mysql = MySQL()

app = Flask(__name__)
app.config.from_object(__name__)
app.config.from_envvar('IROOM_SETTINGS', silent=True)
mysql.init_app(app)
last_value = [0,0,0,0,0]

def event_sensor():
	while True:		   
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute ("select valor from sensors where nombre='temperature' order by time desc")
		temperatura = int(cursor.fetchone()[0])
		if temperatura != last_value[0]:
			sensor = {"tipo":"temperatura", "valor":temperatura}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[0] = temperatura
			#flash('Actualizado sensor de temperatura')

		cursor.execute ("select valor from sensors where nombre='humidity' order by time desc")
		humedad = int(cursor.fetchone()[0])
		if humedad != last_value[1]:
			sensor = {"tipo":"humedad", "valor":humedad}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[1] = humedad
			#flash('Actualizado sensor de humedad')

		cursor.execute ("select valor from sensors where nombre='light' order by time desc")
		luz = int(cursor.fetchone()[0])
		if luz != last_value[2]:
			sensor = {"tipo":"luz", "valor":luz}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[2] = luz
			#flash('Actualizado sensor de luz')
		
		cursor.execute ("select valor from sensors where nombre='sound' order by time desc")
		sonido = int(cursor.fetchone()[0])
		if sonido != last_value[3]:
			sensor = {"tipo":"sonido", "valor":sonido}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[3] = sonido
			#flash('Actualizado sensor de sonido')
			 
		
		cursor.execute ("select valor from sensors where nombre='motion' order by time desc")
		mov = int(cursor.fetchone()[0])
		if mov != last_value[4]:
			sensor = {"tipo":"movimiento", "valor":mov}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[4] = mov
			#flash('Actualizado sensor de movimiento')		

		cursor.close()
		conn.close()
		time.sleep(1)
		

	   
@app.route('/update_sensor')
def sse_request():	  
	return Response(event_sensor(), mimetype='text/event-stream')
	  
@app.route('/')
def main(): 
	return render_template('index.html')
		
@app.route('/sensors')
def sensors():
	return render_template('sensors.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
	error = None
	if request.method == 'POST':
		if request.form['username'] != app.config['USERNAME']:
			error = 'Invalid username'
		elif request.form['password'] != app.config['PASSWORD']:
			error = 'Invalid password'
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
	return render_template('iluminacion.html')

@app.route('/direcciones')
def direcciones():
	return render_template('direcciones.html')

@app.route('/setcolor', methods=['GET'])
def setcolor():
	color = request.args.get('color')
	red = int('0x' + color[1:3], 16)
	green = int('0x' + color[3:5], 16)
	blue = int('0x' + color[5:7], 16)
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("INSERT INTO sensors (nombre, valor) VALUES (%s, %s)",('red', red))
	cursor.execute("INSERT INTO sensors (nombre, valor) VALUES (%s, %s)",('blue', blue))
	cursor.execute("INSERT INTO sensors (nombre, valor) VALUES (%s, %s)",('green', green))
	conn.commit()
	cursor.close()
	conn.close()

	return redirect(url_for('ilumacion'))
	
@app.route('/URL/<codigo>')
def recotar_url(codigo):
	conn = mysql.connect()
	cursor = conn.cursor()

	cursor.execute("SELECT url FROM urls WHERE codigo = %s", (codigo,))
	resultado = cursor.fetchone()
	if resultado:
		return redirect(resultado[0])
	else:
		return redirect(url_for('main'))

#MEJORA
@app.route('/direccion', methods = ['POST'])
def direccion():
	codigo = request.form.get('codigo')
	url = request.form.get('url')
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("INSERT INTO urls (codigo, url) VALUES (%s, %s)",(codigo, url))
	conn.commit()
	cursor.close()
	conn.close()
	return redirect(url_for('direcciones'))


if __name__=='__main__':
	with app.test_request_context():
		app.debug = True
		app.run(host ='0.0.0.0', port = 5000)
		
