const URL = "http://127.0.0.1:8000";

async function actualizar() {
    try {
        // Cargar activos
        const resAct = await fetch(`${URL}/api/activos`);
        const activos = await resAct.json();
        const tbodyActivos = document.getElementById("lista-activos");
        
        if (activos.length === 0) {
            tbodyActivos.innerHTML = `<tr><td colspan="4" class="empty-state">No hay vehículos estacionados actualmente.</td></tr>`;
        } else {
            tbodyActivos.innerHTML = activos.map(v => `
                <tr>
                    <td><strong>#${v.id}</strong></td>
                    <td style="font-weight: 600; letter-spacing: 0.5px;">${v.placa}</td>
                    <td><span class="badge-activo">ACTIVO</span></td>
                    <td style="text-align: center;"><button class="btn-salida" onclick="salida(${v.id})">Registrar Salida</button></td>
                </tr>
            `).join("");
        }

        // Cargar historial
        const resHist = await fetch(`${URL}/api/historial`);
        const historial = await resHist.json();
        const tbodyHistorial = document.getElementById("lista-historial");

        if (historial.length === 0) {
            tbodyHistorial.innerHTML = `<tr><td colspan="5" class="empty-state">Aún no hay registros en el historial.</td></tr>`;
        } else {
            tbodyHistorial.innerHTML = historial.map(v => `
                <tr>
                    <td><strong>#${v.id}</strong></td>
                    <td style="font-weight: 600; letter-spacing: 0.5px;">${v.placa}</td>
                    <td>${new Date(v.hora_entrada).toLocaleTimeString()}</td>
                    <td>${v.hora_salida ? new Date(v.hora_salida).toLocaleTimeString() : '-'}</td>
                    <td><span class="badge-pago">$${v.monto_pagado.toFixed(2)} USD</span></td>
                </tr>
            `).join("");
        }
    } catch (error) {
        console.error("Error al actualizar los datos:", error);
    }
}

async function registrar() {
    const input = document.getElementById("placa");
    const placa = input.value.trim();

    if (!placa) {
        alert("Por favor, ingrese el número de placa.");
        return;
    }

    const res = await fetch(`${URL}/api/ingreso`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ placa })
    });

    if (res.ok) {
        input.value = "";
        actualizar();
    } else {
        alert("Error al registrar el vehículo.");
    }
}

async function salida(id) {
    const res = await fetch(`${URL}/api/salida/${id}`, { method: "POST" });
    
    if (res.ok) {
        const resultado = await res.json();
        alert(`¡Salida procesada con éxito!\nTotal a pagar: $${resultado.monto.toFixed(2)} USD`);
        actualizar();
    } else {
        alert("Error al procesar la salida del vehículo.");
    }
}

// Cargar al iniciar
actualizar();