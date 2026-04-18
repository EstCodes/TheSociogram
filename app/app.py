# Import all libraries
import os
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv
from supabase import create_client, Client

# Cargar variables del archivo .env -> Ahi se ubican las KEYS para API's
load_dotenv()

app = Flask(__name__)

# Se define la variable de la llave URL dada por Supabase
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

# Como se accede de manera local a traves de Supabase, se usa Client-side
supabase: Client = create_client(url, key)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add_node', methods=["POST"])
# Agregamos nodo (estudiante)
def add_node():
    nombre_capturado = request.form.get('nombre')
    edad_capturado = int(request.form.get('edad')) # Ya que en supabase esta especificadoc omo un integer
    genero_capturado = request.form.get('genero')
# llevamos esa info a varisbles de cada column en supabase
    supabase.table('Nodes').insert({
        "nombre": nombre_capturado,
        "edad": edad_capturado,
        "genero": genero_capturado
    }).execute()

    return redirect('/')


@app.route('/add_edge', methods=["POST"])
# Agregamos Edge (Aristas)
def add_edge():
    source_capturado = request.form.get('')
    target_capturado = ...
    weight_capturado = ...

if __name__ == '__main__':
    app.run(debug=True)