"""
Módulo de Modelos de Dominio - Kiosco 'El Mario-Rulo'
Materia: Programación II / Modelado de Sistemas
"""

class Producto:
    def __init__(self, id_producto: int, nombre: str, codigo_barras: str, precio_venta: float, stock_actual: int, stock_minimo: int = 5, estado: str = "Activo"):
        if stock_actual < 0:
            raise ValueError("El stock no puede ser negativo.")
        if precio_venta <= 0:
            raise ValueError("El precio de venta debe ser mayor a 0.")
            
        self.id_producto = id_producto
        self.nombre = nombre
        self.codigo_barras = codigo_barras
        self.precio_venta = precio_venta
        self.stock_actual = stock_actual
        self.stock_minimo = stock_minimo
        self.estado = estado

    def actualizar_stock(self, cantidad: int):
        nuevo_stock = self.stock_actual + cantidad
        if nuevo_stock < 0:
            raise ValueError(f"Stock insuficiente para {self.nombre}. Stock actual: {self.stock_actual}, requerido: {abs(cantidad)}")
        self.stock_actual = nuevo_stock

    def es_stock_bajo(self) -> bool:
        return self.stock_actual <= self.stock_minimo

    def __repr__(self):
        return f"<Producto {self.nombre} - Precio: ${self.precio_venta:.2f} - Stock: {self.stock_actual}>"


class Cliente:
    def __init__(self, dni: str, nombre: str, apellido: str, telefono: str = "", direccion: str = "", estado: str = "Activo"):
        if not dni:
            raise ValueError("El DNI es obligatorio.")
        self.dni = dni
        self.nombre = nombre
        self.apellido = apellido
        self.telefono = telefono
        self.direccion = direccion
        self.estado = estado

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"

    def __repr__(self):
        return f"<Cliente DNI:{self.dni} - {self.nombre_completo}>"


class CuentaCliente:
    def __init__(self, id_cuenta: int, cliente: Cliente, limite_fiado: float = 10000.0, estado: str = "Activa"):
        self.id_cuenta = id_cuenta
        self.cliente = cliente
        self.limite_fiado = limite_fiado
        self.saldo = 0.0  # Representa la deuda pendiente (saldo >= 0)
        self.estado = estado

    def registrar_deuda(self, monto: float):
        if monto <= 0:
            raise ValueError("El monto de la deuda debe ser mayor que 0.")
        if self.estado != "Activa":
            raise ValueError("La cuenta corriente se encuentra inactiva o suspendida.")
        if self.saldo + monto > self.limite_fiado:
            raise ValueError(f"Límite de fiado superado. Saldo actual: ${self.saldo:.2f}, Intento de deuda: ${monto:.2f}, Límite: ${self.limite_fiado:.2f}")
        self.saldo += monto

    def registrar_abono(self, monto: float):
        if monto <= 0:
            raise ValueError("El monto del abono debe ser mayor que 0.")
        if monto > self.saldo:
            raise ValueError(f"El abono (${monto:.2f}) no puede superar la deuda pendiente (${self.saldo:.2f}).")
        self.saldo -= monto

    def __repr__(self):
        return f"<CuentaCliente {self.cliente.nombre_completo} - Deuda: ${self.saldo:.2f} / Limite: ${self.limite_fiado:.2f}>"


class DetalleVenta:
    def __init__(self, producto: Producto, cantidad: int, precio_unitario: float = None):
        if cantidad <= 0:
            raise ValueError("La cantidad vendida debe ser mayor a 0.")
        self.producto = producto
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario if precio_unitario is not None else producto.precio_venta

    def calcular_subtotal(self) -> float:
        return self.cantidad * self.precio_unitario


class Venta:
    def __init__(self, id_venta: int, fecha: str, cliente: Cliente = None):
        self.id_venta = id_venta
        self.fecha = fecha
        self.cliente = cliente
        self.detalles = []
        self.total = 0.0
        self.estado = "Confirmada"

    def agregar_detalle(self, producto: Producto, cantidad: int):
        detalle = DetalleVenta(producto, cantidad)
        self.detalles.append(detalle)
        self.calcular_total()

    def calcular_total(self) -> float:
        self.total = sum(d.calcular_subtotal() for d in self.detalles)
        return self.total
