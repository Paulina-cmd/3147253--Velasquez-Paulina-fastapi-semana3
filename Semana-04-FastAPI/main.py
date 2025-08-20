from fastapi import FastAPI
from datetime import datetime
import time
from routers import productos
from exceptions import ProductoNoEncontradoError, ISBNDuplicadoError, DatosProductoInvalidosError

app = FastAPI(
    title="API de Productos - Tienda Online",
    description="API para gestión de productos de una tienda online",
    version="1.0.0"
)

# Incluir routers
app.include_router(productos.router)

@app.middleware("http")
async def manejar_tiempo_solicitud(request, call_next):
    """Middleware para medir el tiempo de procesamiento de solicitudes"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

@app.get("/")
async def root():
    """Endpoint raíz con información de la API"""
    return {
        "message": "Bienvenido a la API de Productos",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "Obtener todos los productos": "GET /productos",
            "Obtener un producto": "GET /productos/{id}",
            "Crear producto": "POST /productos",
            "Actualizar producto": "PUT /productos/{id}",
            "Eliminar producto": "DELETE /productos/{id}",
            "Buscar productos": "GET /productos/buscar?q=term",
            "Estadísticas": "GET /productos/estadisticas"
        }
    }

@app.get("/health")
async def health_check():
    """Endpoint para verificar el estado de la API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

# Manejadores de excepciones globales
@app.exception_handler(ProductoNoEncontradoError)
async def producto_no_encontrado_handler(request, exc):
    return {
        "success": False,
        "error_code": "PRODUCTO_NO_ENCONTRADO",
        "message": exc.detail,
        "timestamp": datetime.now().isoformat()
    }

@app.exception_handler(ISBNDuplicadoError)
async def isbn_duplicado_handler(request, exc):
    return {
        "success": False,
        "error_code": "ISBN_DUPLICADO",
        "message": exc.detail,
        "timestamp": datetime.now().isoformat()
    }

@app.exception_handler(DatosProductoInvalidosError)
async def datos_invalidos_handler(request, exc):
    return {
        "success": False,
        "error_code": "DATOS_INVALIDOS",
        "message": exc.detail,
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)