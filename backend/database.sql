-- Creación de la tabla única para el control del estacionamiento
CREATE TABLE IF NOT EXISTS estacionamiento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    placa TEXT NOT NULL,
    hora_entrada DATETIME NOT NULL,
    hora_salida DATETIME DEFAULT NULL,
    monto_pagado REAL DEFAULT 0.0,
    estado TEXT DEFAULT 'ACTIVO' -- Valores posibles: 'ACTIVO', 'FINALIZADO'
);