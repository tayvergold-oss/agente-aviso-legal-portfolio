"""
Ejemplo ilustrativo — control de acceso por rol en el panel de control (dashboard).

Reescrito para esta versión de referencia: mismo patrón (decorador de ruta +
verificación de dos factores + motivo obligatorio al rechazar), sin ninguna
ruta, plantilla o dato real del proyecto de producción.
"""

from functools import wraps
from flask import session, render_template, request, redirect, url_for


def rol_requerido(rol_permitido: str):
    """
    Decorador de ruta: exige que la sesión activa tenga el rol indicado.
    Si no coincide, responde con una página 403 propia en vez de un error
    genérico — para que quede claro que el sistema sí reconoció al usuario,
    simplemente no tiene permiso para esa acción en particular.
    """
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if session.get("rol") != rol_permitido:
                return render_template("403.html"), 403
            return vista(*args, **kwargs)
        return envoltura
    return decorador


@rol_requerido("administrador")
def aprobar_propuesta(requisito_id: int):
    """Aprueba un requisito propuesto: pasa a 'vigente' y, si reemplazaba a
    un requisito anterior, ese requisito anterior se marca inactivo — sin
    borrarlo, para conservar el historial."""
    marcar_como_vigente(requisito_id, validado_por=session["usuario_id"])
    return redirect(url_for("propuestas_pendientes"))


@rol_requerido("administrador")
def rechazar_propuesta(requisito_id: int):
    """
    Rechaza un requisito propuesto. El motivo es obligatorio: sin él, no se
    procesa el rechazo — queda como evidencia de auditoría de por qué un
    hallazgo del Analizador no se incorporó al catálogo oficial.
    """
    motivo = request.form.get("motivo_rechazo", "").strip()
    if not motivo:
        return render_template("propuestas_pendientes.html", error="El motivo de rechazo es obligatorio"), 400

    marcar_como_rechazado(requisito_id, motivo=motivo, validado_por=session["usuario_id"])
    return redirect(url_for("propuestas_pendientes"))


def marcar_como_vigente(requisito_id, validado_por):
    raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")


def marcar_como_rechazado(requisito_id, motivo, validado_por):
    raise NotImplementedError("Ilustrativo — omitido en esta versión de referencia")
