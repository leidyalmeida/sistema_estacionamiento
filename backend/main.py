from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import math
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_NAME = "estacionamiento.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS estacionamiento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                placa TEXT NOT NULL,
                hora_entrada DATETIME NOT NULL,
                hora_salida DATETIME DEFAULT NULL,
                monto_pagado REAL DEFAULT 0.0,
                estado TEXT DEFAULT 'ACTIVO'
            );
        """)
init_db()

class Vehiculo(BaseModel):
    placa: str

@app.post("/api/ingreso")
def registrar_ingreso(vehiculo: Vehiculo):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO estacionamiento (placa, hora_entrada, estado) VALUES (?, ?, 'ACTIVO')",
                       (vehiculo.placa.upper(), datetime.now().isoformat()))
        conn.commit()
    return {"mensaje": "Ingreso registrado"}

@app.get("/api/activos")
def obtener_activos():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estacionamiento WHERE estado = 'ACTIVO'")
    res = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return res

@app.get("/api/historial")
def obtener_historial():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estacionamiento WHERE estado = 'FINALIZADO' ORDER BY id DESC")
    res = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return res

@app.post("/api/salida/{id}")
def registrar_salida(id: int):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estacionamiento WHERE id = ? AND estado = 'ACTIVO'", (id,))
    vehiculo = cursor.fetchone()
    if not vehiculo: raise HTTPException(status_code=404, detail="No encontrado")
    
    entrada = datetime.fromisoformat(vehiculo["hora_entrada"])
    salida = datetime.now()
    monto = max(0.50, math.ceil((salida - entrada).total_seconds() / 3600) * 0.50)
    
    cursor.execute("UPDATE estacionamiento SET hora_salida = ?, monto_pagado = ?, estado = 'FINALIZADO' WHERE id = ?",
                   (salida.isoformat(), monto, id))
    conn.commit()
    conn.close()
    return {"monto": monto, "mensaje": "Salida exitosa"}