import logging
from contextlib import contextmanager, asynccontextmanager
from typing import Generator, AsyncGenerator, Optional
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool, AsyncConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres import PostgresStore
from langgraph.store.postgres.aio import AsyncPostgresStore
from src.config import settings

logger = logging.getLogger(__name__)

# Parámetros recomendados para psycopg3 con LangGraph
# autocommit=True: requerido para setup() y CREATE INDEX CONCURRENTLY
# prepare_threshold=0: prepara sentencias desde la primera ejecución
# row_factory=dict_row: entrega resultados como diccionarios (evita TypeErrors)
connection_kwargs = {
    "autocommit": True,
    "prepare_threshold": 0,
    "row_factory": dict_row,
}


# Pool de conexiones síncrono compartido
pool = ConnectionPool(
    conninfo=settings.DATABASE_URL,
    max_size=20,
    kwargs=connection_kwargs,
    open=False,
)

# Checkpointer y Store síncronos
checkpointer = PostgresSaver(pool)
store = PostgresStore(pool)


def init_storage(timeout: float = 5.0) -> bool:
    """Abre el pool síncrono y ejecuta setup() de las tablas si no existen."""
    try:
        if pool.closed:
            pool.open(wait=True, timeout=timeout)
        checkpointer.setup()
        store.setup()
        logger.info(
            "Almacenamiento síncrono de PostgreSQL (Checkpointer y Store) inicializado."
        )
        return True
    except Exception as e:
        logger.error(
            "Error al inicializar almacenamiento síncrono de PostgreSQL: %s", e
        )
        raise


def close_storage() -> None:
    """Cierra el pool síncrono de forma segura."""
    try:
        if not pool.closed:
            pool.close()
            logger.info("Pool síncrono de PostgreSQL cerrado correctamente.")
    except Exception as e:
        logger.warning("Error al cerrar pool síncrono de PostgreSQL: %s", e)


@contextmanager
def lifespan(timeout: float = 5.0) -> Generator[dict, None, None]:
    """Gestor de ciclo de vida sincrónico para scripts, CLI o tareas batch."""
    logger.info("Lifespan (Sync): Iniciando recursos...")
    init_storage(timeout=timeout)
    try:
        yield {
            "pool": pool,
            "checkpointer": checkpointer,
            "store": store,
        }
    finally:
        logger.info("Lifespan (Sync): Liberando recursos...")
        close_storage()


# ---------------------------------------------------------------------------
# STACK ASINCRÓNICO (100% Nativo para FastAPI / Uvicorn)
# ---------------------------------------------------------------------------


@asynccontextmanager
async def async_lifespan(app=None, timeout: float = 5.0) -> AsyncGenerator[dict, None]:
    """Gestor de ciclo de vida (Lifespan) 100% asincrónico para FastAPI.

    - Usa AsyncConnectionPool para no bloquear el event loop.
    - Instancia AsyncPostgresSaver y AsyncPostgresStore con el event loop activo.
    - Ejecuta migraciones asíncronas con await setup().
    - Cierra el pool asíncrono con await close() en el teardown.

    Uso en FastAPI:
        app = FastAPI(lifespan=async_lifespan)
    """
    logger.info("Async Lifespan: Iniciando pool y recursos asíncronos...")

    # 1. Crear el pool asíncrono
    async_pool = AsyncConnectionPool(
        conninfo=settings.DATABASE_URL,
        max_size=20,
        kwargs=connection_kwargs,
        open=False,
    )

    # 2. Abrir pool y correr migraciones sin bloquear el event loop
    await async_pool.open(wait=True, timeout=timeout)

    # 3. Instanciar saver y store asíncronos (requieren loop activo en su __init__)
    async_checkpointer = AsyncPostgresSaver(async_pool)
    async_store = AsyncPostgresStore(async_pool)

    await async_checkpointer.setup()
    await async_store.setup()
    logger.info("Async Lifespan: Checkpointer y Store asíncronos listos.")

    # Si se recibe una app FastAPI, dejamos los recursos disponibles en app.state
    if app is not None and hasattr(app, "state"):
        app.state.pool = async_pool
        app.state.checkpointer = async_checkpointer
        app.state.store = async_store

    try:
        yield {
            "pool": async_pool,
            "checkpointer": async_checkpointer,
            "store": async_store,
        }
    finally:
        logger.info("Async Lifespan: Cerrando pool de conexiones asíncrono...")
        if not async_pool.closed:
            await async_pool.close()
        logger.info("Async Lifespan: Pool asíncrono cerrado correctamente.")
