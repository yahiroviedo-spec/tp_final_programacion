"""
Programa Principal y Menú Interactivo - Kiosco 'El Mario-Rulo'
Materia: Programación II / Modelado de Sistemas
Instituto Técnico Superior Córdoba - Tecnicatura en Desarrollo de Software
"""

import sys
import unittest
from modelos import Producto, Cliente
from casos_de_uso import ServicioKiosco
from ordenamiento import selection_sort_productos_por_precio, bubble_sort_cuentas_por_deuda
from test_kiosco import TestSuiteCompleta


def cargar_datos_iniciales(servicio: ServicioKiosco):
    """Carga productos y clientes iniciales basados en el Kiosco 'El Mario-Rulo'."""
    # Productos
    servicio.agregar_producto(Producto(1, "Coca Cola 500ml", "779001", 1500.0, stock_actual=15, stock_minimo=5))
    servicio.agregar_producto(Producto(2, "Alfajor Guaymallén", "779002", 600.0, stock_actual=30, stock_minimo=10))
    servicio.agregar_producto(Producto(3, "Galletas Pepitos", "779003", 1200.0, stock_actual=4, stock_minimo=5)) # Alerta stock
    servicio.agregar_producto(Producto(4, "Cerveza Quilmes 1L", "779004", 2800.0, stock_actual=8, stock_minimo=3))
    servicio.agregar_producto(Producto(5, "Yerba Playadito 500g", "779005", 2200.0, stock_actual=6, stock_minimo=4))

    # Clientes
    c1 = Cliente("35111222", "Cristian", "Fernandez", telefono="351-5551234")
    c2 = Cliente("40333444", "Laura", "Alvarez", telefono="351-5555678")
    c3 = Cliente("28999888", "Yoel", "Peralta", telefono="351-5559012")

    cta1 = servicio.agregar_cliente_con_cuenta(c1, limite_fiado=15000.0)
    cta2 = servicio.agregar_cliente_con_cuenta(c2, limite_fiado=10000.0)
    cta3 = servicio.agregar_cliente_con_cuenta(c3, limite_fiado=8000.0)

    # Deudas iniciales para demostración
    cta1.registrar_deuda(7600.0)
    cta2.registrar_deuda(3200.0)
    cta3.registrar_deuda(1500.0)


def mostrar_menu():
    print("\n" + "=" * 55)
    print("      SISTEMA DE GESTIÓN DE KIOSCO 'EL MARIO-RULO'")
    print("              Trabajo Final - Programación II")
    print("=" * 55)
    print("1. Ver Catálogo de Productos (Ordenar con Selection Sort)")
    print("2. Registrar Venta al Contado (CU2)")
    print("3. Registrar Venta Fiada / Cuenta Corriente (CU3)")
    print("4. Registrar Abono / Pago de Deuda (CU4)")
    print("5. Ver Cuentas Corrientes y Deudores (Ordenar con Bubble Sort)")
    print("6. Actualizar Precios de Productos (CU8)")
    print("7. Ejecutar Pruebas Automatizadas (pytest / unittest)")
    print("8. Salir")
    print("=" * 55)


def main():
    servicio = ServicioKiosco()
    cargar_datos_iniciales(servicio)

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción (1-8): ").strip()

        if opcion == "1":
            print("\n--- CATÁLOGO DE PRODUCTOS ---")
            productos_list = list(servicio.productos.values())
            sub_op = input("¿Desea ordenar los productos por precio? (1: Menor a Mayor / 2: Mayor a Menor / N: No): ").strip()
            
            if sub_op == "1":
                productos_list = selection_sort_productos_por_precio(productos_list, descendente=False)
                print("\n[Productos ordenados por Selección (Menor a Mayor Precio)]")
            elif sub_op == "2":
                productos_list = selection_sort_productos_por_precio(productos_list, descendente=True)
                print("\n[Productos ordenados por Selección (Mayor a Menor Precio)]")

            print(f"{'CÓDIGO':<10} | {'PRODUCTO':<25} | {'PRECIO':<10} | {'STOCK':<8} | {'ESTADO':<10}")
            print("-" * 72)
            for p in productos_list:
                alerta = " (¡BAJO!)" if p.es_stock_bajo() else ""
                print(f"{p.codigo_barras:<10} | {p.nombre:<25} | ${p.precio_venta:<9.2f} | {p.stock_actual:<8}{alerta:<9}")

        elif opcion == "2":
            print("\n--- REGISTRAR VENTA AL CONTADO (CU2) ---")
            items = []
            while True:
                cod = input("Ingrese código de barras (o 'FIN' para terminar): ").strip()
                if cod.upper() == "FIN":
                    break
                if cod not in servicio.productos:
                    print("❌ Producto no encontrado.")
                    continue
                try:
                    cant = int(input(f"Cantidad para {servicio.productos[cod].nombre}: "))
                    items.append((cod, cant))
                except ValueError:
                    print("❌ Cantidad inválida.")

            if items:
                try:
                    venta, alertas = servicio.registrar_venta(items)
                    print(f"\n✅ Venta #{venta.id_venta} registrada con éxito. Total: ${venta.total:.2f}")
                    for alt in alertas:
                        print(f"⚠️ {alt}")
                except ValueError as e:
                    print(f"❌ Error al procesar venta: {e}")

        elif opcion == "3":
            print("\n--- REGISTRAR VENTA FIADA (CU3) ---")
            dni = input("Ingrese DNI del cliente: ").strip()
            if dni not in servicio.clientes:
                print("❌ Cliente no registrado.")
                continue
            
            cuenta = servicio.cuentas.get(dni)
            print(f"Cliente: {cuenta.cliente.nombre_completo} | Deuda Actual: ${cuenta.saldo:.2f} | Límite: ${cuenta.limite_fiado:.2f}")
            
            items = []
            while True:
                cod = input("Ingrese código de barras (o 'FIN' para terminar): ").strip()
                if cod.upper() == "FIN":
                    break
                if cod not in servicio.productos:
                    print("❌ Producto no encontrado.")
                    continue
                try:
                    cant = int(input(f"Cantidad para {servicio.productos[cod].nombre}: "))
                    items.append((cod, cant))
                except ValueError:
                    print("❌ Cantidad inválida.")

            if items:
                try:
                    venta, nuevo_saldo, alertas = servicio.registrar_venta_fiada(dni, items)
                    print(f"\n✅ Venta fiada #{venta.id_venta} confirmada. Total: ${venta.total:.2f}")
                    print(f"💳 Nuevo saldo de deuda del cliente: ${nuevo_saldo:.2f}")
                    for alt in alertas:
                        print(f"⚠️ {alt}")
                except ValueError as e:
                    print(f"❌ Error al registrar venta fiada: {e}")

        elif opcion == "4":
            print("\n--- REGISTRAR ABONO / PAGO DE DEUDA (CU4) ---")
            dni = input("Ingrese DNI del cliente: ").strip()
            if dni not in servicio.cuentas:
                print("❌ Cuenta no encontrada.")
                continue
            cuenta = servicio.cuentas[dni]
            print(f"Cliente: {cuenta.cliente.nombre_completo} | Deuda Pendiente: ${cuenta.saldo:.2f}")
            try:
                monto = float(input("Monto a abonar: $"))
                nuevo_saldo = servicio.registrar_abono_deuda(dni, monto)
                print(f"✅ Abono registrado correctamente. Deuda remanente: ${nuevo_saldo:.2f}")
            except ValueError as e:
                print(f"❌ Error al abonar: {e}")

        elif opcion == "5":
            print("\n--- CUENTAS CORRIENTES Y DEUDORES ---")
            cuentas_list = list(servicio.cuentas.values())
            sub_op = input("¿Ordenar deudores con Bubble Sort? (1: Mayor Deuda primero / N: No): ").strip()
            
            if sub_op == "1":
                cuentas_list = bubble_sort_cuentas_por_deuda(cuentas_list, descendente=True)
                print("\n[Cuentas ordenadas por Bubble Sort (Mayor a Menor Deuda)]")

            print(f"{'DNI':<10} | {'CLIENTE':<25} | {'DEUDA':<12} | {'LÍMITE':<12} | {'ESTADO':<8}")
            print("-" * 75)
            for c in cuentas_list:
                print(f"{c.cliente.dni:<10} | {c.cliente.nombre_completo:<25} | ${c.saldo:<11.2f} | ${c.limite_fiado:<11.2f} | {c.estado:<8}")

        elif opcion == "6":
            print("\n--- ACTUALIZAR PRECIOS (CU8) ---")
            tipo = input("1. Aumento masivo por porcentaje (%) / 2. Modificar un producto individual: ").strip()
            if tipo == "1":
                try:
                    pct = float(input("Porcentaje de aumento (ej: 15 para 15%): "))
                    mod = servicio.actualizar_precios(porcentaje_aumento=pct)
                    print(f"✅ Se actualizaron {len(mod)} productos con un +{pct}%")
                except ValueError as e:
                    print(f"❌ Error: {e}")
            elif tipo == "2":
                cod = input("Código del producto: ").strip()
                try:
                    np = float(input("Nuevo precio de venta: $"))
                    mod = servicio.actualizar_precios(codigo_barras=cod, nuevo_precio=np)
                    print(f"✅ Precio de {mod[0]['nombre']} actualizado de ${mod[0]['precio_anterior']:.2f} a ${mod[0]['precio_nuevo']:.2f}")
                except ValueError as e:
                    print(f"❌ Error: {e}")

        elif opcion == "7":
            print("\n--- EJECUTANDO BATERÍA DE PRUEBAS AUTOMATIZADAS ---")
            suite = unittest.TestLoader().loadTestsFromTestCase(TestSuiteCompleta)
            runner = unittest.TextTestRunner(verbosity=2)
            runner.run(suite)

        elif opcion == "8":
            print("\n¡Gracias por utilizar el sistema del Kiosco 'El Mario-Rulo'! Éxitos en la entrega final.")
            break
        else:
            print("❌ Opción inválida. Intente de nuevo.")

if __name__ == "__main__":
    main()
