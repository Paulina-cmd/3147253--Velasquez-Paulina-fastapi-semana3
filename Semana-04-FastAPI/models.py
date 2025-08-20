from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class ProductoBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100, example="Laptop Gaming")
    descripcion: Optional[str] = Field(None, max_length=500, example="Laptop para juegos con RTX 4060")
    precio: float = Field(..., gt=0, example=1500.99)
    stock: int = Field(0, ge=0, example=10)
    categoria: str = Field(..., min_length=1, max_length=50, example="Tecnología")
    disponible: bool = Field(True, example=True)
    rating: float = Field(0.0, ge=0.0, le=5.0, example=4.5)
    isbn: Optional[str] = Field(None, min_length=10, max_length=17, example="978-1234567890")
    is_bestseller: bool = Field(False, example=False)
    
    @validator('nombre')
    def nombre_no_puede_ser_solo_espacios(cls, v):
        """Valida que el nombre no esté vacío o contenga solo espacios"""
        if v.strip() == '':
            raise ValueError('El nombre del producto no puede estar vacío o contener solo espacios')
        return v.title()
    
    @validator('descripcion', pre=True, always=True)
    def descripcion_puede_ser_nula(cls, v):
        """Convierte strings vacíos en None para descripciones opcionales"""
        if v is None or v == "":
            return None
        return v
    
    @validator('precio')
    def precio_debe_ser_positivo(cls, v):
        """Valida que el precio sea positivo"""
        if v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return round(v, 2)
    
    @validator('stock')
    def stock_no_puede_ser_negativo(cls, v):
        """Valida que el stock no sea negativo"""
        if v < 0:
            raise ValueError('El stock no puede ser negativo')
        return v
    
    @validator('isbn')
    def validar_isbn(cls, v):
        """Valida el formato ISBN si se proporciona"""
        if v is not None:
            # Validación básica de ISBN (puedes mejorarla)
            if not v.replace("-", "").isalnum():
                raise ValueError('ISBN debe contener solo letras, números y guiones')
        return v
    
    @validator('rating')
    def validar_rating_bestseller(cls, v, values):
        """Valida que los bestsellers tengan rating alto"""
        if values.get('is_bestseller', False) and v < 4.0:
            raise ValueError('Los productos bestseller deben tener rating >= 4.0')
        return v

class ProductoCreate(ProductoBase):
    pass

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=500)
    precio: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    categoria: Optional[str] = Field(None, min_length=1, max_length=50)
    disponible: Optional[bool] = None
    rating: Optional[float] = Field(None, ge=0.0, le=5.0)
    isbn: Optional[str] = Field(None, min_length=10, max_length=17)
    is_bestseller: Optional[bool] = None
    
    @validator('nombre')
    def nombre_no_puede_ser_solo_espacios(cls, v):
        if v is not None and v.strip() == '':
            raise ValueError('El nombre no puede estar vacío o contener solo espacios')
        return v.title() if v else v
    
    @validator('precio')
    def precio_debe_ser_positivo(cls, v):
        if v is not None and v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return round(v, 2) if v else v
    
    @validator('stock')
    def stock_no_puede_ser_negativo(cls, v):
        if v is not None and v < 0:
            raise ValueError('El stock no puede ser negativo')
        return v

class Producto(ProductoBase):
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime

    class Config:
        from_attributes = True

# Base de datos simulada
productos_db: List[Producto] = []
ultimo_id = 0