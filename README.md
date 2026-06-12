# Quotes App

API REST para guardar y consultar citas de libros y personas.

## Stack
- **FastAPI** — API REST
- **SQLite** — Base de datos (archivo `data/quotes.db`)
- **Docker** — Contenedorización

## Estructura
```
quotes-app/
├── docker-compose.yml
├── api/
│   ├── Dockerfile
│   ├── main.py         # Endpoints
│   ├── models.py       # Tabla SQLite
│   ├── schemas.py      # Validación de datos
│   └── requirements.txt
└── data/
    └── quotes.db       # Generado automáticamente (ignorado por git)
```

## Levantar en desarrollo

```bash
docker compose up --build
```

La API queda disponible en http://localhost:8000
Documentación interactiva en http://localhost:8000/docs

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/quotes` | Crear cita |
| GET | `/quotes` | Listar citas (soporta `?q=búsqueda&author=autor`) |
| GET | `/quotes/random` | Cita aleatoria |
| GET | `/quotes/{id}` | Obtener cita por ID |
| PUT | `/quotes/{id}` | Editar cita |
| DELETE | `/quotes/{id}` | Eliminar cita |

## Ejemplo de uso

```bash
# Crear una cita
curl -X POST http://localhost:8000/quotes \
  -H "Content-Type: application/json" \
  -d '{"text": "La imaginación es más importante que el conocimiento", "author": "Einstein", "source": "Entrevista 1929"}'

# Buscar citas
curl "http://localhost:8000/quotes?q=imaginación"

# Cita aleatoria
curl http://localhost:8000/quotes/random
```

## Despliegue en servidor CasaOS

```bash
git pull
docker compose up -d --build
```
