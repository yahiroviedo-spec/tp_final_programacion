"""
Módulo de Algoritmos de Ordenamiento - Kiosco 'El Mario-Rulo'
Materia: Programación II / Modelado de Sistemas

Implementación manual de algoritmos de ordenamiento clásicos vistos en la cursada
(Selection Sort y Bubble Sort) para cumplir la consigna del Trabajo Final.
"""

from modelos import Producto, CuentaCliente


def selection_sort_productos_por_precio(productos: list[Producto], descendente: bool = False) -> list[Producto]:
    """
    Algoritmo de Ordenamiento por Selección (Selection Sort).
    Ordena una lista de objetos Producto por su precioVenta sin modificar la lista original.
    """
    lista = list(productos) # Copia de trabajo
    n = len(lista)
    
    for i in range(n):
        indice_extremo = i
        for j in range(i + 1, n):
            if descendente:
                if lista[j].precio_venta > lista[indice_extremo].precio_venta:
                    indice_extremo = j
            else:
                if lista[j].precio_venta < lista[indice_extremo].precio_venta:
                    indice_extremo = j
        
        # Intercambio (swap)
        lista[i], lista[indice_extremo] = lista[indice_extremo], lista[i]
        
    return lista


def bubble_sort_cuentas_por_deuda(cuentas: list[CuentaCliente], descendente: bool = True) -> list[CuentaCliente]:
    """
    Algoritmo de Ordenamiento Burbuja (Bubble Sort).
    Ordena una lista de CuentaCliente según el saldo de la deuda.
    Por defecto ordena de MAYOR a MENOR deuda (descendente = True).
    """
    lista = list(cuentas)
    n = len(lista)
    
    for i in range(n - 1):
        intercambiado = False
        for j in range(0, n - i - 1):
            condicion = (lista[j].saldo < lista[j + 1].saldo) if descendente else (lista[j].saldo > lista[j + 1].saldo)
            if condicion:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                intercambiado = True
        if not intercambiado:
            break
            
    return lista
