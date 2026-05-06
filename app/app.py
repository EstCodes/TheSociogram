# Import all libraries
import os
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv
from supabase import create_client, Client

import pandas
# This is to diagram
import networkx as nx
from pyvis.network import Network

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
    # Aqui le pedimos a supabase que nos entregue todos los usuarios (Nodos) con su nombre y ID
    response = supabase.table('Nodes').select('id', 'nombre').execute()
    data = response.data

    return render_template('index.html', users=response.data)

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

    print("DATOS RECIBIDOS DEL HTML:", request.form)

    source_capturado_raw = request.form.get('source_id')
    target_capturado_raw = request.form.get('target_id')
    weight_capturado_raw = request.form.get('weight')

    # El escudo se queda igual
    if not source_capturado_raw or not target_capturado_raw or not weight_capturado_raw:
        return "Error: Faltan datos.", 400

    # LA CORRECCIÓN: Dejamos los IDs como texto, solo convertimos el peso
    source_capturado = source_capturado_raw
    target_capturado = target_capturado_raw
    weight_capturado = int(weight_capturado_raw) # El peso sí sigue siendo un número

    try:
        weight_capturado
    except ValueError:
        return "Error: El peso debe ser un numero", 400
    
    if weight_capturado < 0 or weight_capturado > 10:
        return "Error: El peso debe ser de 0 a 10", 400

    # Inserción en Supabase (esto se queda igual)
    supabase.table('Edges').insert({
        "source_id": source_capturado,
        "target_id": target_capturado,
        "weight": weight_capturado
    }).execute()

    return redirect('/')

def weight_to_color(weight):
        # Para identificar que peso es que color y consecutivamente usar esos valors para determinar el calculo del color tipo rgb
        weight = max(1, min(weight, 10))
        ratio = (weight-1)/9

        # Hacer el calculo de rojo, verde para determinar la combinacion rgb
        red = int(255 * (1-ratio))
        green = int(255 * ratio)
        blue = 0

        return f"rgb({red}, {green}, {blue})"

# Incluimos la ruta hacia el generador del sociorama
@app.route('/generate_graph', methods=["POST"])
def generate_graph():
    # Cogemos los nodos y edges en la DB
    nodes_response = supabase.table('Nodes').select('id', 'nombre').execute()
    edges_response = supabase.table('Edges').select('source_id', 'target_id', 'weight').execute()

    # Convertimos los datos en un dataframe, inicilamente son diccionarios
    nodes_df = pandas.DataFrame(nodes_response.data)
    edges_df = pandas.DataFrame(edges_response.data)

    # Creamos el grafico, en blanco
    grafo = nx.DiGraph()

    # Esto es un bucle para escanear por todo el database, o sea row por row
    for index, row in nodes_df.iterrows():
        # Entonces ahi donde dice id, nombre se remplaza por el de la row que se scaneo
        grafo.add_node(str(row["id"]), label=row["nombre"], title=row["nombre"])

    # Se incluyen los edge, tambien itera por toda la database row por row
    for index, row in edges_df.iterrows():
        weight = int(row["weight"])
        color= weight_to_color(weight)
        grafo.add_edge(
            # Este es quien se comunica
            str(row["source_id"]),
            # Este es a dodne se dirige
            str(row["target_id"]),
            # Este es la fuerza de la conexion
            weight=int(row["weight"]),
            value=int(row["weight"]),
            # Si queremos hacer una relacion, debemos identificar de donde a donde se muestra el peso
            title=f"{row['source_id']} → {row['target_id']} | Peso: {row['weight']}",
            label=str(row["weight"]),
            arrows="to",
            color=color
        )


    net = Network(
        height="750px",
        width="100%",
        bgcolor="#111111",
        font_color="white",
        cdn_resources="in_line",
        # Incluimos direccion
        directed=True,

    )

    net.barnes_hut()
    net.from_nx(grafo)

    net.write_html("templates/graph.html", notebook=False)

    return render_template("graph.html")

    

if __name__ == '__main__':
    app.run(debug=True)