from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "proyecto": "Sistema de Reservas Hoteleras",
        "estado": "demo online",
        "nota": "funcionando sin Redis en la nube"
    })

@app.route("/habitaciones")
def habitaciones():
    return jsonify([
        {"habitacion": 1, "estado": "disponible"},
        {"habitacion": 2, "estado": "disponible"},
        {"habitacion": 3, "estado": "disponible"},
        {"habitacion": 4, "estado": "disponible"},
        {"habitacion": 5, "estado": "disponible"},
    ])

@app.route("/disponibilidad/<habitacion>")
def disponibilidad(habitacion):
    return jsonify({
        "habitacion": habitacion,
        "fechas": ["2026-07-15", "2026-07-16"]
    })

@app.route("/reserva/<habitacion>/<fecha>")
def reserva(habitacion, fecha):
    return jsonify({
        "habitacion": habitacion,
        "fecha": fecha,
        "estado": "simulado (sin Redis en cloud)"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)