from contextlib import asynccontextmanager
import asyncpg
from asyncpg import Pool
from config import Settings

class DB: 
    def __init__(self, user: str, password: str, host: str, port: int, database: str, config: Settings):
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.database = database
        self._config = config
        self._pool: Pool | None = None

    def _build_dsn(self):
        dsn = f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
        return dsn

    @property
    def pool(self) -> Pool:
        if self._pool is None:
            raise RuntimeError("Connection pool has not been initialized. Call 'create_pool' first.")
        return self._pool


    async def is_pool_initialized(self) -> bool:
        return self._pool is not None
            
    async def create_pool(self):
        dsn: str = self._build_dsn()
        self._pool = await asyncpg.create_pool(
            dsn=dsn,
            min_size=self._config.pg_min_size,
            max_size=self._config.pg_max_size,
            max_inactive_connection_lifetime=self._config.pg_max_inactive_connection_lifetime,
            command_timeout=self._config.pg_timeout
        )

    async def execute(self, query: str, *args):
        if self._pool is None:
            await self.create_pool()
        async with self.get_connection() as connection:
            return await connection.execute(query, *args)

    @asynccontextmanager
    async def get_connection(self):
        if self._pool is None:
            await self.create_pool()
        conn = await self.pool.acquire()
        try:
            yield conn
        finally:
            await self.pool.release(conn)

    async def startup(self):
        if self._pool is None:
            await self.create_pool()

    async def shutdown(self):
        if self._pool:
            await self._pool.close()

    async def health_check(self) -> bool:
        if not self._pool:
            return False
        try:
            async with self._pool.acquire() as connection:
                await connection.execute("SELECT 1")
            return True
        except Exception as e:
            print(f"Health check failed: {e}")
            return False

   