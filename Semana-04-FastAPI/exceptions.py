from fastapi import HTTPException, status

class ProductoNoEncontradoError(HTTPException):
    def __init__(self, producto_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {producto_id} no encontrado"
        )

class ISBNDuplicadoError(HTTPException):
    def __init__(self, isbn: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un producto con ISBN {isbn}"
        )

class DatosProductoInvalidosError(HTTPException):
    def __init__(self, mensaje: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Datos de producto inválidos: {mensaje}"
        )

class ProductoNoDisponibleError(HTTPException):
    def __init__(self, producto_id: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Producto con ID {producto_id} no está disponible"
        )

class StockInsuficienteError(HTTPException):
    def __init__(self, producto_id: str, stock_actual: int, cantidad_solicitada: int):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stock insuficiente para producto {producto_id}. "
                   f"Stock actual: {stock_actual}, solicitado: {cantidad_solicitada}"
        )