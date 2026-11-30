
import os
import certifi
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

URI = os.getenv("MONGODB_URI")

try:
    client = MongoClient(
        URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=10000
    )

    client.admin.command("ping")

    db = client["sample_mflix"]
    movies = db["movies"]

    print("Conexion exitosa a MongoDB Atlas")

except PyMongoError as error:
    print("Error de conexion:", error)
    exit()


def insertar_pelicula():
    print("\n--- INSERTAR PELICULA ---")

    titulo = input("Titulo: ")
    year = int(input("Anio: "))
    genero = input("Genero: ")
    director = input("Director: ")

    pelicula = {
        "title": titulo,
        "year": year,
        "genres": [genero],
        "directors": [director]
    }

    resultado = movies.insert_one(pelicula)

    print("Pelicula insertada correctamente.")
    print("ID:", resultado.inserted_id)


def consultar_peliculas():
    print("\n--- CONSULTAR PELICULAS ---")

    titulo = input("Titulo a buscar (Enter para mostrar): ")

    if titulo:
        filtro = {"title": {"$regex": titulo, "$options": "i"}}
    else:
        filtro = {}

    resultado = movies.find(filtro).limit(10)

    peliculas = list(resultado)

    if not peliculas:
        print("No se encontraron peliculas.")
        return

    for pelicula in peliculas:
        print("\nID:", pelicula["_id"])
        print("Titulo:", pelicula.get("title", "Sin titulo"))
        print("Anio:", pelicula.get("year", "Sin anio"))
        print("Genero:", pelicula.get("genres", []))
        print("Director:", pelicula.get("directors", []))


def actualizar_pelicula():
    print("\n--- ACTUALIZAR PELICULA ---")

    titulo = input("Titulo de la pelicula a buscar: ")

    pelicula = movies.find_one(
        {"title": {"$regex": titulo, "$options": "i"}}
    )

    if pelicula is None:
        print("Pelicula no encontrada.")
        return

    print("\nPelicula encontrada:", pelicula.get("title"))
    print("Anio:", pelicula.get("year"))

    nuevo_titulo = input("Nuevo titulo (Enter para conservar): ")
    nuevo_year = input("Nuevo anio (Enter para conservar): ")

    cambios = {}

    if nuevo_titulo:
        cambios["title"] = nuevo_titulo

    if nuevo_year:
        cambios["year"] = int(nuevo_year)

    if not cambios:
        print("No se realizaron cambios.")
        return

    resultado = movies.update_one(
        {"_id": pelicula["_id"]},
        {"$set": cambios}
    )

    if resultado.modified_count > 0:
        print("Pelicula actualizada correctamente.")
    else:
        print("La pelicula no tuvo cambios.")


def eliminar_pelicula():
    print("\n--- ELIMINAR PELICULA ---")

    titulo = input("Titulo de la pelicula a buscar: ")

    pelicula = movies.find_one(
        {"title": {"$regex": titulo, "$options": "i"}}
    )

    if pelicula is None:
        print("Pelicula no encontrada.")
        return

    print("\nPelicula encontrada:", pelicula.get("title"))
    confirmacion = input("Deseas eliminarla? (s/n): ")

    if confirmacion.lower() == "s":
        resultado = movies.delete_one(
            {"_id": pelicula["_id"]}
        )

        if resultado.deleted_count > 0:
            print("Pelicula eliminada correctamente.")
    else:
        print("Operacion cancelada.")


def menu():
    while True:
        print("\n===== CRUD DE PELICULAS =====")
        print("1. Insertar pelicula")
        print("2. Consultar peliculas")
        print("3. Actualizar pelicula")
        print("4. Eliminar pelicula")
        print("5. Salir")

        opcion = input("Selecciona una opcion: ")

        try:
            if opcion == "1":
                insertar_pelicula()

            elif opcion == "2":
                consultar_peliculas()

            elif opcion == "3":
                actualizar_pelicula()

            elif opcion == "4":
                eliminar_pelicula()

            elif opcion == "5":
                print("Programa finalizado.")
                break

            else:
                print("Opcion no valida.")

        except (PyMongoError, ValueError) as error:
            print("Error:", error)


menu()

client.close()
