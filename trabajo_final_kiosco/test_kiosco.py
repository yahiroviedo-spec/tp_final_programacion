"""
Módulo de Pruebas Automatizadas con Pytest / Unittest - Kiosco 'El Mario-Rulo'
Materia: Programación II / Modelado de Sistemas

Contiene al menos 1 test por cada Clase Implementada y 1 test por cada Caso de Uso Implementado,
además de tests para los algoritmos de ordenamiento.
"""

import sys
import unittest
from modelos import Producto, Cliente, CuentaCliente, Venta, DetalleVenta
from casos_de_uso import ServicioKiosco
from ordenamiento import selection_sort_productos_por_precio, bubble_sort_cuentas_por_deuda

# ==========================================
# PRUEBAS PARA CLASES (Mínimo 4 clases)
# ==========================================

def test_clase_producto():
    """Test 1: Verifica la creación y actualización de stock de la clase Producto."""
    p = Producto(id_producto=1, nombre="Alfajor Guaymallén", codigo_barras="779001", precio_venta=500.0, stock_actual=10, stock_minimo=3)
    assert p.nombre == "Alfajor Guaymallén"
    assert p.precio_venta == 500.0
    p.actualizar_stock(-5)
    assert p.stock_actual == 5
    assert not p.es_stock_bajo()
    p.actualizar_stock(-3)
    assert p.stock_actual == 2
    assert p.es_stock_bajo() is True


def test_clase_cliente():
    """Test 2: Verifica la instanciación y propiedades de la clase Cliente."""
    c = Cliente(dni="35123456", nombre="Juan", apellido="Pérez", telefono="3519876543")
    assert c.dni == "35123456"
    assert c.nombre_completo == "Juan Pérez"
    assert c.estado == "Activo"


def test_clase_cuenta_cliente():
    """Test 3: Verifica la lógica de deuda y abono en CuentaCliente."""
    c = Cliente(dni="40111222", nombre="Maria", apellido="Gomez")
    cuenta = CuentaCliente(id_cuenta=1, cliente=c, limite_fiado=5000.0)
    assert cuenta.saldo == 0.0
    
    cuenta.registrar_deuda(2000.0)
    assert cuenta.saldo == 2000.0
    
    cuenta.registrar_abono(500.0)
    assert cuenta.saldo == 1500.0


def test_clase_venta_y_detalle():
    """Test 4: Verifica el cálculo de total en la clase Venta y DetalleVenta."""
    p1 = Producto(1, "Coca Cola 500ml", "779002", 1200.0, 20)
    p2 = Producto(2, "Galletas Oreo", "779003", 1500.0, 15)
    
    v = Venta(id_venta=100, fecha="2026-11-26 10:00:00")
    v.agregar_detalle(p1, 2)  # 2 * 1200 = 2400
    v.agregar_detalle(p2, 1)  # 1 * 1500 = 1500
    
    assert len(v.detalles) == 2
    assert v.calcular_total() == 3900.0


# ==========================================
# PRUEBAS PARA CASOS DE USO (Mínimo 4 CU)
# ==========================================

def test_cu_registrar_venta_contado():
    """Test CU1: Procesa una venta al contado y descuenta el stock correctamente."""
    servicio = ServicioKiosco()
    p1 = Producto(1, "Pepitos", "1001", 1000.0, 10, stock_minimo=2)
    servicio.agregar_producto(p1)
    
    venta, alertas = servicio.registrar_venta([("1001", 3)])
    assert venta.total == 3000.0
    assert p1.stock_actual == 7
    assert len(alertas) == 0


def test_cu_registrar_venta_fiada():
    """Test CU2: Registra una venta a crédito sumando la deuda a la cuenta corriente del cliente."""
    servicio = ServicioKiosco()
    p1 = Producto(1, "Yerba Mate 500g", "1002", 2500.0, 10)
    servicio.agregar_producto(p1)
    c1 = Cliente("33444555", "Carlos", "Lopez")
    cuenta = servicio.agregar_cliente_con_cuenta(c1, limite_fiado=10000.0)
    
    venta, nuevo_saldo, _ = servicio.registrar_venta_fiada("33444555", [("1002", 2)])
    assert venta.total == 5000.0
    assert nuevo_saldo == 5000.0
    assert cuenta.saldo == 5000.0
    assert p1.stock_actual == 8


def test_cu_registrar_abono_deuda():
    """Test CU3: Registra un pago parcial a la cuenta corriente del cliente y disminuye la deuda."""
    servicio = ServicioKiosco()
    c1 = Cliente("22111000", "Ana", "Torres")
    cuenta = servicio.agregar_cliente_con_cuenta(c1, limite_fiado=5000.0)
    cuenta.registrar_deuda(3000.0)
    
    nuevo_saldo = servicio.registrar_abono_deuda("22111000", 1200.0)
    assert nuevo_saldo == 1800.0
    assert cuenta.saldo == 1800.0


def test_cu_actualizar_precios():
    """Test CU4: Actualiza masivamente los precios de los productos y mantiene historial."""
    servicio = ServicioKiosco()
    p1 = Producto(1, "Chocolate", "2001", 1000.0, 10)
    p2 = Producto(2, "Chicle", "2002", 200.0, 50)
    servicio.agregar_producto(p1)
    servicio.agregar_producto(p2)
    
    modificados = servicio.actualizar_precios(porcentaje_aumento=10.0)  # +10%
    assert p1.precio_venta == 1100.0
    assert p2.precio_venta == 220.0
    assert len(modificados) == 2


# ==========================================
# PRUEBAS PARA ALGORITMOS DE ORDENAMIENTO
# ==========================================

def test_algoritmo_selection_sort():
    """Test Ordenamiento: Verifica que Selection Sort ordene correctamente los productos por precio."""
    p1 = Producto(1, "Barato", "001", 300.0, 10)
    p2 = Producto(2, "Caro", "002", 2500.0, 10)
    p3 = Producto(3, "Medio", "003", 1200.0, 10)
    
    ordenados = selection_sort_productos_por_precio([p1, p2, p3], descendente=False)
    precios = [p.precio_venta for p in ordenados]
    assert precios == [300.0, 1200.0, 2500.0]


def test_algoritmo_bubble_sort_deudores():
    """Test Ordenamiento: Verifica que Bubble Sort ordene las cuentas por saldo deudor descendente."""
    c1 = Cliente("1", "A", "A")
    cuenta1 = CuentaCliente(1, c1)
    cuenta1.saldo = 1000.0
    
    c2 = Cliente("2", "B", "B")
    cuenta2 = CuentaCliente(2, c2)
    cuenta2.saldo = 5000.0
    
    c3 = Cliente("3", "C", "C")
    cuenta3 = CuentaCliente(3, c3)
    cuenta3.saldo = 2500.0
    
    ordenadas = bubble_sort_cuentas_por_deuda([cuenta1, cuenta2, cuenta3], descendente=True)
    saldos = [c.saldo for c in ordenadas]
    assert saldos == [5000.0, 2500.0, 1000.0]


# Runner ejecutable con unittest para entornos donde pytest no esté instalado directamente
class TestSuiteCompleta(unittest.TestCase):
    def test_run_all(self):
        test_clase_producto()
        test_clase_cliente()
        test_clase_cuenta_cliente()
        test_clase_venta_y_detalle()
        test_cu_registrar_venta_contado()
        test_cu_registrar_venta_fiada()
        test_cu_registrar_abono_deuda()
        test_cu_actualizar_precios()
        test_algoritmo_selection_sort()
        test_algoritmo_bubble_sort_deudores()

if __name__ == "__main__":
    unittest.main()
