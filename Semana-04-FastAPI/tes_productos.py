import pytest
from fastapi.testclient import TestClient
from main import app
from models.productos import productos_db, Producto
from datetime import datetime

client = TestClient(app)

def test_crear_producto_exitoso():
    """Test creación exitosa de producto"""
    producto_data = {
        "nombre": "Laptop HP",
        "descripcion": "Laptop para trabajo",
        "precio": 899.99,
        "stock": 15,
        "categoria": "Tecnología",
        "disponible": True,
        "rating": 4.2,
        "isbn": "978-1234567890",
        "is_bestseller": False
    }
    
    response = client.post("/productos/", json=producto_data)
    assert response.status_code == 201
    data = response.json()
    assert data["nombre"] == "Laptop Hp"
    assert data["precio"] == 899.99
    assert data["id"] == 1

def test_crear_producto_isbn_duplicado():
    """Test que falla por ISBN duplicado"""
    producto_data = {
        "nombre": "Laptop Dell",
        "descripcion": "Otra laptop",
        "precio": 999.99,
        "stock": 10,
        "categoria": "Tecnología",
        "disponible": True,
        "rating": 4.0,
        "isbn": "978-1234567890",  # Mismo ISBN que el anterior
        "is_bestseller": False
    }
    
    response = client.post("/productos/", json=producto_data)
    assert response.status_code == 400
    assert "ISBN_DUPLICADO" in response.json()["error_code"]

def test_obtener_producto_no_encontrado():
    """Test que falla por producto no encontrado"""
    response = client.get("/productos/999")
    assert response.status_code == 404
    assert "PRODUCTO_NO_ENCONTRADO" in response.json()["error_code"]

def test_buscar_productos_termino_corto():
    """Test que falla por término de búsqueda muy corto"""
    response = client.get("/productos/buscar/?q=a")
    assert response.status_code == 400
    assert "DATOS_INVALIDOS" in response.json()["error_code"]

def test_estadisticas_productos():
    """Test de endpoint de estadísticas"""
    response = client.get("/productos/estadisticas/")
    assert response.status_code == 200
    data = response.json()
    assert "total_productos" in data
    assert "productos_disponibles" in data
    assert "rating_promedio" in data

def test_health_check():
    """Test del endpoint de health check"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"