from flask import Flask, jsonify, request
import os
import redis

app = Flask(__name__)

# =========================
# CONEXIÓN A REDIS (SEGURA)
# =========================
try:
    r = redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        decode_responses=True
    )
    r.ping()  # prueba conexión
except:
    r = None


# =========================
# HOME
# =========================
@app.route("/")
def home():
    return jsonify({
        "proyecto": "Sistema de Reservas Hoteleras",
        "motor": "Flask + Redis (opcional en cloud)"
    })


# =========================
# HABITACIONES
# =========================
@app.route("/habitaciones")
def habitaciones():
    habitaciones = []

    for i in range(1, 11):
        habitaciones.append({
            "habitacion": i,
            "estado": "disponible"
        })

    return jsonify(habitaciones)


# =========================
# DISPONIBILIDAD
# =========================
@app.route("/disponibilidad/<habitacion>")
def disponibilidad(habitacion):

    if not r:
        return jsonify({"error": "Redis no disponible"}), 500

    datos = r.zrange(f"availability:{habitacion}", 0, -1)

    return jsonify({
        "habitacion": habitacion,
        "fechas": datos
    })


# =========================
# VER RESERVA
# =========================
@app.route("/reserva/<habitacion>/<fecha>", methods=["GET"])
def ver_reserva(habitacion, fecha):

    if not r:
        return jsonify({"error": "Redis no disponible"}), 500

    data = r.get(f"reserva:{habitacion}:{fecha}")

    if not data:
        return jsonify({
            "mensaje": "No existe reserva para esta habitación y fecha"
        }), 404

    return jsonify({
        "reserva": data
    })


# =========================
# RESERVAR
# =========================
@app.route("/reservar/<habitacion>/<fecha>", methods=["POST"])
def reservar(habitacion, fecha):

    if not r:
        return jsonify({"error": "Redis no disponible"}), 500

    usuario = request.json.get("usuario", "anonimo") if request.is_json else "anonimo"

    key = f"availability:{habitacion}"
    fechas = r.zrange(key, 0, -1)

    if fecha not in fechas:
        return jsonify({"error": "Fecha no disponible"}), 400

    lock = r.set(f"lock:{habitacion}:{fecha}", "1", nx=True, ex=30)

    if not lock:
        return jsonify({"error": "Habitación ocupada"}), 409

    r.zrem(key, fecha)

    reserva = {
        "habitacion": habitacion,
        "fecha": fecha,
        "usuario": usuario,
        "estado": "confirmada"
    }

    r.set(f"reserva:{habitacion}:{fecha}", str(reserva))

    return jsonify({
        "mensaje": "Reserva confirmada",
        "datos": reserva
    })


# =========================
# RUN (IMPORTANTE PARA RENDER)
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))