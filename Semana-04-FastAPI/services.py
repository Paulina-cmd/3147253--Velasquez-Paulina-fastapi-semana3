from typing import List, Optional
from datetime import datetime
from models.productos import Producto, ProductoCreate, ProductoUpdate, productos_db, ultimo_id
from exceptions import ProductoNoEncontradoError, ISBNDuplicadoError, DatosProductoInvalidosError

class ProductoService:
    @staticmethod
    def obtener_todos(
        disponible: Optional[bool] = None, 
        categoria: Optional[str] = None,
        precio_max: Optional[float] = None
    ) -> List[Producto]:
        productos_filtrados = productos_db
        
        if disponible is not None:
            productos_filtrados = [p for p in productos_filtrados if p.disponible == disponible]
            
        if categoria:
            categoria_lower = categoria.lower()
            productos_filtrados = [p for p in productos_filtrados if p.categoria.lower() == categoria_lower]
        
        if precio_max is not None:
            if precio_max <= 0:
                raise DatosProductoInvalidosError("El precio máximo debe ser mayor a 0")
            productos_filtrados = [p for p in productos_filtrados if p.precio <= precio_max]
        
        return productos_filtrados

    @staticmethod
    def obtener_por_id(producto_id: int) -> Producto:
        for producto in productos_db:
            if producto.id == producto_id:
                return producto
        raise ProductoNoEncontradoError(str(producto_id))

    @staticmethod
    def crear(producto_data: ProductoCreate) -> Producto:
        global ultimo_id
        
        # Verificar ISBN duplicado
        if producto_data.isbn:
            for producto in productos_db:
                if producto.isbn == producto_data.isbn:
                    raise ISBNDuplicadoError(producto_data.isbn)
        
        # Crear nuevo producto
        ultimo_id += 1
        ahora = datetime.now()
        
        nuevo_producto = Producto(
            id=ultimo_id,
            **producto_data.dict(),
            fecha_creacion=ahora,
            fecha_actualizacion=ahora
        )
        
        productos_db.append(nuevo_producto)
        return nuevo_producto

    @staticmethod
    def actualizar(producto_id: int, producto_data: ProductoUpdate) -> Producto:
        producto = ProductoService.obtener_por_id(producto_id)
        
        # Verificar ISBN duplicado (si se está actualizando)
        if producto_data.isbn is not None:
            for p in productos_db:
                if p.id != producto_id and p.isbn == producto_data.isbn:
                    raise ISBNDuplicadoError(producto_data.isbn)
        
        # Actualizar campos
        update_data = producto_data.dict(exclude_unset=True)
        for campo, valor in update_data.items():
            if valor is not None:
                setattr(producto, campo, valor)
        
        producto.fecha_actualizacion = datetime.now()
        return producto

    @staticmethod
    def eliminar(producto_id: int) -> Producto:
        for i, producto in enumerate(productos_db):
            if producto.id == producto_id:
                return productos_db.pop(i)
        raise ProductoNoEncontradoError(str(producto_id))

    @staticmethod
    def buscar(
        q: str, 
        min_rating: Optional[float] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None
    ) -> List[Producto]:
        if len(q.strip()) < 2:
            raise DatosProductoInvalidosError("El término de búsqueda debe tener al menos 2 caracteres")
        
        q_lower = q.lower()
        resultados = []
        
        for producto in productos_db:
            if (q_lower in producto.nombre.lower() or 
                (producto.descripcion and q_lower in producto.descripcion.lower())):
                
                if min_rating is not None and producto.rating < min_rating:
                    continue
                    
                if min_price is not None and producto.precio < min_price:
                    continue
                    
                if max_price is not None and producto.precio > max_price:
                    continue
                
                resultados.append(producto)
        
        return resultados

    @staticmethod
    def obtener_estadisticas() -> dict:
        total_productos = len(productos_db)
        productos_disponibles = sum(1 for p in productos_db if p.disponible)
        
        if total_productos > 0:
            precios = [p.precio for p in productos_db]
            rating_promedio = sum(p.rating for p in productos_db) / total_productos
            precio_promedio = sum(precios) / total_productos
            precio_max = max(precios)
            precio_min = min(precios)
            
            # Estadísticas por categoría
            categorias = {}
            for p in productos_db:
                if p.categoria not in categorias:
                    categorias[p.categoria] = 0
                categorias[p.categoria] += 1
        else:
            rating_promedio = precio_promedio = precio_max = precio_min = 0
            categorias = {}

        return {
            "total_productos": total_productos,
            "productos_disponibles": productos_disponibles,
            "productos_no_disponibles": total_productos - productos_disponibles,
            "rating_promedio": round(rating_promedio, 2),
            "precio_promedio": round(precio_promedio, 2),
            "precio_mas_alto": precio_max,
            "precio_mas_bajo": precio_min,
            "productos_por_categoria": categorias
        }