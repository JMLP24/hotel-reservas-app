from flask import Flask, jsonify, request
import redis
import json

app = Flask(__name__)

# Conexión a Redis
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

# 👇 AQUÍ PEGAS EL BLOQUE DE DISPONIBILIDAD
if r.zcard("availability:101") == 0:
    r.zadd("availability:101", {
        "2026-07-20": 20260720,
        "2026-07-21": 20260721,
        "2026-07-22": 20260722
    })

# -----------------------
# HABITACIONES
# -----------------------
@app.route("/habitaciones")
def habitaciones():
    habitaciones = []

    for i in range(1, 11):
        habitaciones.append({
            "habitacion": i,
            "estado": "disponible"
        })

    return jsonify(habitaciones)

# -----------------------
# DISPONIBILIDAD
# -----------------------
@app.route("/disponibilidad/<habitacion>")
def disponibilidad(habitacion):
    datos = r.zrange(f"availability:{habitacion}", 0, -1)

    return jsonify({
        "habitacion": habitacion,
        "fechas": datos
    })

# -----------------------
# RESERVAR
# -----------------------
@app.route("/reservar/<habitacion>/<fecha>", methods=["POST"])
def reservar(habitacion, fecha):

    data = request.get_json(silent=True) or {}
    usuario = data.get("usuario", "anonimo")

    key = f"availability:{habitacion}"

    fechas = r.zrange(key, 0, -1)

    if fecha not in fechas:
        return jsonify({"error": "Fecha no disponible"}), 400

    # bloqueo
    lock = r.set(f"lock:{habitacion}:{fecha}", "1", nx=True, ex=30)

    if not lock:
        return jsonify({"error": "Habitación ocupada"}), 409

    # quitar disponibilidad
    r.zrem(key, fecha)

    # guardar reserva en JSON
    reserva = {
        "habitacion": habitacion,
        "fecha": fecha,
        "usuario": usuario,
        "estado": "confirmada"
    }

    r.set(f"reserva:{habitacion}:{fecha}", json.dumps(reserva))

    return jsonify({
        "mensaje": "Reserva confirmada",
        "datos": reserva
    })

# -----------------------
# VER RESERVA
# -----------------------
@app.route("/reserva/<habitacion>/<fecha>", methods=["GET"])
def ver_reserva(habitacion, fecha):

    data = r.get(f"reserva:{habitacion}:{fecha}")

    if not data:
        return jsonify({
            "mensaje": "No existe reserva para esta habitación y fecha"
        }), 404

    return jsonify({
        "reserva": json.loads(data)
    })

# -----------------------
# RUN APP
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)