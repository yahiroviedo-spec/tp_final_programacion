"""
Módulo de Casos de Uso - Kiosco 'El Mario-Rulo'
Materia: Programación II / Modelado de Sistemas
"""

from datetime import datetime
from modelos import Producto, Cliente, CuentaCliente, Venta


class ServicioKiosco:
    """Controlador principal de servicios y casos de uso del sistema."""

    def __init__(self):
        self.productos = {}        # {codigo_barras: Producto}
        self.clientes = {}         # {dni: Cliente}
        self.cuentas = {}          # {dni: CuentaCliente}
        self.ventas = []           # Lista de Venta
        self.historial_precios = [] # Lista de registros de cambios de precio
        self._contador_ventas = 1

    # --- Métodos auxiliares de carga ---
    def agregar_producto(self, producto: Producto):
        if producto.codigo_barras in self.productos:
            raise ValueError(f"Ya existe un producto con el código de barras {producto.codigo_barras}")
        self.productos[producto.codigo_barras] = producto

    def agregar_cliente_con_cuenta(self, cliente: Cliente, limite_fiado: float = 10000.0) -> CuentaCliente:
        if cliente.dni in self.clientes:
            raise ValueError(f"Ya existe un cliente registrado con el DNI {cliente.dni}")
        self.clientes[cliente.dni] = cliente
        id_cuenta = len(self.cuentas) + 1
        cuenta = CuentaCliente(id_cuenta=id_cuenta, cliente=cliente, limite_fiado=limite_fiado)
        self.cuentas[cliente.dni] = cuenta
        return cuenta

    # ==========================================
    # CASO DE USO 1: Registrar Venta al Contado (CU2)
    # ==========================================
    def registrar_venta(self, items: list[tuple[str, int]]) -> tuple[Venta, list[str]]:
        """
        items: lista de tuplas (codigo_barras, cantidad)
        Retorna (Venta, alertas_stock)
        """
        if not items:
            raise ValueError("Una venta debe contener al menos un producto.")

        # 1. Validación de existencias y stock
        detalles_preparados = []
        for codigo_barras, cantidad in items:
            if codigo_barras not in self.productos:
                raise ValueError(f"Producto con código {codigo_barras} no encontrado.")
            producto = self.productos[codigo_barras]
            if cantidad <= 0:
                raise ValueError(f"La cantidad debe ser mayor a 0 para {producto.nombre}.")
            if producto.stock_actual < cantidad:
                raise ValueError(f"Stock insuficiente para {producto.nombre}. Stock actual: {producto.stock_actual}, solicitado: {cantidad}.")
            detalles_preparados.append((producto, cantidad))

        # 2. Creación y cálculo de venta
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        venta = Venta(id_venta=self._contador_ventas, fecha=fecha_actual)
        self._contador_ventas += 1

        alertas_stock = []
        for producto, cantidad in detalles_preparados:
            venta.agregar_detalle(producto, cantidad)
            # Descontar stock
            producto.actualizar_stock(-cantidad)
            if producto.es_stock_bajo():
                alertas_stock.append(f"¡ALERTA STOCK MÍNIMO! Producto '{producto.nombre}' quedó con {producto.stock_actual} unidades.")

        self.ventas.append(venta)
        return venta, alertas_stock

    # ==========================================
    # CASO DE USO 2: Registrar Venta Fiada (CU3)
    # ==========================================
    def registrar_venta_fiada(self, dni_cliente: str, items: list[tuple[str, int]]) -> tuple[Venta, float, list[str]]:
        """
        Registra una venta fiada asociando la deuda a la cuenta corriente del cliente.
        Retorna (Venta, nuevo_saldo_deuda, alertas_stock)
        """
        if dni_cliente not in self.clientes:
            raise ValueError(f"El cliente con DNI {dni_cliente} no existe en el sistema.")
        
        cuenta = self.cuentas.get(dni_cliente)
        if not cuenta or cuenta.estado != "Activa":
            raise ValueError(f"El cliente DNI {dni_cliente} no posee una cuenta corriente activa.")

        # Primero registramos la venta para validar stock y calcular total
        venta, alertas_stock = self.registrar_venta(items)
        venta.cliente = cuenta.cliente

        # Intentar registrar la deuda en la cuenta corriente
        try:
            cuenta.registrar_deuda(venta.total)
        except ValueError as e:
            # Si falla la deuda (ej. excede límite), revertimos el stock y la venta
            for detalle in venta.detalles:
                detalle.producto.actualizar_stock(detalle.cantidad)
            self.ventas.remove(venta)
            self._contador_ventas -= 1
            raise e

        return venta, cuenta.saldo, alertas_stock

    # ==========================================
    # CASO DE USO 3: Registrar Abono de Deuda (CU4)
    # ==========================================
    def registrar_abono_deuda(self, dni_cliente: str, monto_abono: float) -> float:
        """
        Registra un abono a la cuenta corriente del cliente.
        Retorna el nuevo saldo de deuda.
        """
        if dni_cliente not in self.cuentas:
            raise ValueError(f"No existe cuenta corriente registrada para el cliente DNI {dni_cliente}.")

        cuenta = self.cuentas[dni_cliente]
        cuenta.registrar_abono(monto_abono)
        return cuenta.saldo

    # ==========================================
    # CASO DE USO 4: Actualizar Precios (CU8)
    # ==========================================
    def actualizar_precios(self, codigo_barras: str = None, porcentaje_aumento: float = None, nuevo_precio: float = None) -> list[dict]:
        """
        Actualiza precios individualmente o masivamente por porcentaje de aumento, guardando historial.
        """
        modificados = []
        fecha = datetime.now().strftime("%Y-%m-%d")

        def _actualizar_individual(prod: Producto, n_precio: float):
            precio_anterior = prod.precio_venta
            prod.precio_venta = round(n_precio, 2)
            registro = {
                "id_producto": prod.id_producto,
                "nombre": prod.nombre,
                "precio_anterior": precio_anterior,
                "precio_nuevo": prod.precio_venta,
                "fecha": fecha
            }
            self.historial_precios.append(registro)
            modificados.append(registro)

        if codigo_barras:
            if codigo_barras not in self.productos:
                raise ValueError(f"Producto con código {codigo_barras} no encontrado.")
            prod = self.productos[codigo_barras]
            if nuevo_precio is not None:
                if nuevo_precio <= 0:
                    raise ValueError("El nuevo precio debe ser mayor a 0.")
                _actualizar_individual(prod, nuevo_precio)
            elif porcentaje_aumento is not None:
                calculado = prod.precio_venta * (1 + porcentaje_aumento / 100.0)
                _actualizar_individual(prod, calculado)
        elif porcentaje_aumento is not None:
            # Aumento masivo para todos los productos
            for prod in self.productos.values():
                calculado = prod.precio_venta * (1 + porcentaje_aumento / 100.0)
                _actualizar_individual(prod, calculado)

        return modificados
