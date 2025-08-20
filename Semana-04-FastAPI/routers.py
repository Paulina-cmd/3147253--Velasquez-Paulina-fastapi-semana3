from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from models.productos import Producto, ProductoCreate, ProductoUpdate
from services.producto_service import ProductoService
from exceptions import ProductoNoEncontradoError, ISBNDuplicadoError, DatosProductoInvalidosError
import time

router = APIRouter(prefix="/productos", tags=["Productos"])

def simular_retraso_db():
    """Simula un pequeño retraso de base de datos"""
    time.sleep(0.1)

@router.get("/", response_model=List[Producto], status_code=status.HTTP_200_OK)
async def obtener_todos_los_productos(
    disponible: Optional[bool] = None, 
    categoria: Optional[str] = None,
    precio_max: Optional[float] = None
):
    """Obtiene todos los productos, con filtros opcionales"""
    try:
        simular_retraso_db()
        return ProductoService.obtener_todos(disponible, categoria, precio_max)
    except DatosProductoInvalidosError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@router.get("/{producto_id}", response_model=Producto, status_code=status.HTTP_200_OK)
async def obtener_producto(producto_id: int):
    """Obtiene un producto específico por su ID."""
    try:
        simular_retraso_db()
        return ProductoService.obtener_por_id(producto_id)
    except ProductoNoEncontradoError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@router.post("/", response_model=Producto, status_code=status.HTTP_201_CREATED)
async def crear_producto(producto: ProductoCreate):
    """Crea un nuevo producto."""
    try:
        simular_retraso_db()
        return ProductoService.crear(producto)
    except ISBNDuplicadoError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@router.put("/{producto_id}", response_model=Producto, status_code=status.HTTP_200_OK)
async def actualizar_producto(producto_id: int, producto_actualizado: ProductoUpdate):
    """Actualiza un producto existente."""
    try:
        simular_retraso_db()
        return ProductoService.actualizar(producto_id, producto_actualizado)
    except (ProductoNoEncontradoError, ISBNDuplicadoError) as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@router.delete("/{producto_id}", status_code=status.HTTP_200_OK)
async def eliminar_producto(producto_id: int):
    """Elimina un producto existente."""
    try:
        simular_retraso_db()
        producto_eliminado = ProductoService.eliminar(producto_id)
        return {
            "message": "Producto eliminado correctamente",
            "producto_eliminado": producto_eliminado
        }
    except ProductoNoEncontradoError as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@router.get("/buscar/", response_model=List[Producto])
async def buscar_productos(
    q: str = Query(..., description="Término de búsqueda"),
    min_rating: Optional[float] = Query(None, ge=0.0, le=5.0, description="Rating mínimo"),
    min_price: Optional[float] = Query(None, ge=0, description="Precio mínimo"),
    max_price: Optional[float] = Query(None, ge=0, description="Precio máximo")
):
    """Busca productos por término en nombre o descripción"""
    try:
        return ProductoService.buscar(q, min_rating, min_price, max_price)
    except DatosProductoInvalidosError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en la búsqueda: {str(e)}"
        )

@router.get("/estadisticas/")
async def estadisticas_productos():
    """Obtiene estadísticas de los productos"""
    try:
        return ProductoService.obtener_estadisticas()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener estadísticas: {str(e)}"
        )