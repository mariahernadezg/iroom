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
		#SENSOR DE TEMPERATURA
		#Establecemos la conexion con la base de datos   
		conn = mysql.connect()
		cursor = conn.cursor()

		#Obtenemos el último valor de temperatura
		cursor.execute ("select valor from sensors where nombre='temperature' order by time desc")
		temperatura = int(cursor.fetchone()[0])
		if temperatura != last_value[0]: 							#Comprobar si ha cambiado
			#Creamos y enviamos el JSON mediante SSE
			sensor = {"tipo":"temperatura", "valor":temperatura}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[0] = temperatura
			#flash('Actualizado sensor de temperatura')
			 
		
		"""PARTE 2: ARRIBA TIENE UN EJEMPLO DE ATUALIZACIÓN DEL SENSOR DE TEMPERATURA POR SSE CUANDO
		SE HA ACTUALIZADO EL VALOR EN LA BASE DE DATOS
		ESCRIBA LE CODIGO PARA EL RESTO DE SENSORES """

		#SENSOR DE HUMEDAD
		cursor.execute ("select valor from sensors where nombre='humidity' order by time desc")
		humedad = int(cursor.fetchone()[0])

		if humedad != last_value[1]:
			sensor = {"tipo":"humedad", "valor":humedad}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[1] = humedad

		#SENSOR DE LUZ
		cursor.execute ("select valor from sensors where nombre='light' order by time desc")
		luz = int(cursor.fetchone()[0])

		if luz != last_value[2]:
			sensor = {"tipo":"luz", "valor":luz}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[2] = luz

		#SENSOR DE SONIDO 
		cursor.execute ("select valor from sensors where nombre='sound' order by time desc")
		sonido = int(cursor.fetchone()[0])

		if sonido != last_value[3]:
			sensor = {"tipo":"sonido", "valor":sonido}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[3] = sonido

		#SENSOR DE MOVIMIENTO
		cursor.execute ("select valor from sensors where nombre='motion' order by time desc")
		movimiento = int(cursor.fetchone()[0])

		if movimiento != last_value[4]:
			sensor = {"tipo":"movimiento", "valor":movimiento}
			data_json = json.dumps(sensor)
			print (sensor)
			yield 'data: %s\n\n' % str(data_json)
			last_value[4] = movimiento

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

#PARTE 2 VISUALIZACION EN LOS SENSORES
#Cuando se recibe una peticion GET a /sensors se devuelve la pagina sensors.html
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

#PARTE 2B: BUSCADOR DE URL
@app.route('/URL/<codigo>')
def recortar_URL(codigo):

    #Comprobamos si el usuario ha iniciado sesion
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    #Conexion con la base de datos
    conn = mysql.connect()
    cursor = conn.cursor()

    #Buscamos la URL asociada al codigo
    cursor.execute("SELECT url FROM urls WHERE codigo=%s", (codigo,))
    resultado = cursor.fetchone()


    #Comprobamos si existe el codigo, si no redirigimos a página principal
    if resultado is not None:
        return redirect(resultado[0])
    else:
        return redirect(url_for('main'))

@app.route('/iluminacion')
def iluminacion():
	return render_template('iluminacion.html')
	

@app.route('/setcolor', methods=['GET'])
def setcolor():
	
	"""
	PARTE 3: INSERTE AQUI EL CÓDIGO PARA GUARDAR EL COLOR DE LA BASE DE DATOS 
	CUANDO SE RECIBE DESDE EL CLIENTE POR AJAX
	""" 
	#Recibimos el parametro mediante GET, obtenemos el color enviado mediante AJAX
	color = request.args.get('color')
	#Extraemos los colores RGB
	red = int('0x' + color[1:3], 16)
	green = int('0x' + color[3:5], 16)
	blue = int('0x' + color[5:7], 16)

	#Establecemos la conexion con la base de datos
	conn = mysql.connect()
	cursor = conn.cursor()

	#Insertamos los valores RGB en la tabla de la base de datos
	cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)", ('red', red))
	cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)", ('green', green))
	cursor.execute("INSERT INTO sensors(nombre, valor) VALUES (%s, %s)", ('blue', blue))

	#Guardamos los cambios en la base de datos
	conn.commit()

	#Devolvemos el color al cliente
	return jsonify({"color": color})

#MEJORA: Inserción de direcciones desde la web

@app.route('/direcciones')
def direcciones():
    return render_template('direcciones.html')


@app.route('/direccion', methods=['POST'])
def direccion():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    codigo = request.form.get('codigo')
    url = request.form.get('url')
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO urls (codigo, url) VALUES (%s, %s)", (codigo, url))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('direcciones'))

if __name__=='__main__':
	with app.test_request_context():
		app.debug = True
		app.run(host ='0.0.0.0')
		
