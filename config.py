import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError

PROJECT_ROOT = Path(__file__).resolve().parent
if not os.getenv("VERCEL"):
    load_dotenv(PROJECT_ROOT / ".env")
    load_dotenv(PROJECT_ROOT / "config.env")

supabase_url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
supabase_key = (
    os.getenv("SUPABASE_PUBLISHABLE_KEY")
    or os.getenv("SUPABASE_ANON_KEY")
    or os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY")
)


def _configured_database_url():
    return (
        os.getenv("SQLALCHEMY_DATABASE_URI")
        or os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_PRISMA_URL")
        or os.getenv("POSTGRES_URL")
    )


def parse_postgresql_url(value: str) -> URL:
    try:
        url = make_url(value)
    except (ArgumentError, ValueError) as error:
        raise ValueError(
            "DATABASE_URL inválida. Copie a URL completa em Supabase → "
            "Connect → Transaction pooler."
        ) from error
    if url.drivername not in ("postgres", "postgresql", "postgresql+psycopg2"):
        raise ValueError("DATABASE_URL deve apontar para um banco PostgreSQL.")
    if not url.host:
        raise ValueError(
            "DATABASE_URL precisa incluir o host do banco. Use a URL completa "
            "do Transaction pooler do Supabase."
        )
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or os.urandom(32)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    @staticmethod
    def get_database_type():
        database_url = _configured_database_url()
        if database_url:
            scheme = database_url.partition("://")[0].lower()
            if scheme in ("postgres", "postgresql", "postgresql+psycopg2"):
                return "postgresql"
            if scheme.startswith("mysql"):
                return "mysql"
            if scheme.startswith("sqlite"):
                return "sqlite"
            raise ValueError(f"Esquema de banco de dados não suportado: {scheme}.")

        database_host = os.getenv("DB_HOST") or os.getenv("host", "")
        postgresql_settings = ("user", "password", "host", "dbname")
        mysql_settings = ("DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME")
        default_database_driver = (
            "postgresql"
            if (
                supabase_url
                or any(os.getenv(setting) for setting in postgresql_settings)
                or database_host.lower().endswith(("supabase.co", "supabase.com"))
            )
            else (
                "mysql"
                if any(os.getenv(setting) for setting in mysql_settings)
                else "sqlite"
            )
        )
        database_driver = (
            os.getenv("DB_DRIVER")
            or os.getenv("CURRENT_DATABASE")
            or default_database_driver
        ).strip().lower()
        if database_driver == "postgres":
            database_driver = "postgresql"
        if database_driver not in {"postgresql", "mysql", "sqlite"}:
            raise ValueError(
                "CURRENT_DATABASE/DB_DRIVER deve ser 'postgresql', 'mysql' ou 'sqlite'."
            )
        if supabase_url and database_driver == "sqlite":
            raise ValueError(
                "Este app usa SQLAlchemy; configure DATABASE_URL com a conexão PostgreSQL "
                "do Supabase. SUPABASE_URL e SUPABASE_PUBLISHABLE_KEY não substituem "
                "a URL do banco."
            )
        return database_driver

    @staticmethod
    def get_uri():
        database_url = _configured_database_url()
        if database_url:
            database_driver = Config.get_database_type()
            if database_driver == "postgresql":
                url = parse_postgresql_url(database_url)
                url = url.set(drivername="postgresql+psycopg2")
                query = dict(url.query)
                query["sslmode"] = os.getenv(
                    "DB_SSLMODE", query.get("sslmode", "require")
                )
                return url.set(query=query)
            if database_driver == "mysql" and database_url.startswith("mysql://"):
                return database_url.replace("mysql://", "mysql+pymysql://", 1)
            return database_url

        database_driver = Config.get_database_type()
        if database_driver == "sqlite":
            database_path = os.getenv(
                "DB_PATH",
                os.getenv(
                    "SQLITE_DATABASE_PATH",
                    str(PROJECT_ROOT / "instance" / "purezando.sqlite3"),
                ),
            )
            if database_path != ":memory:":
                database_file = Path(database_path)
                if not database_file.is_absolute():
                    database_file = PROJECT_ROOT / database_file
                database_file = database_file.resolve()
                database_file.parent.mkdir(parents=True, exist_ok=True)
                database_path = str(database_file)
            return URL.create("sqlite", database=database_path)

        if database_driver == "mysql":
            return URL.create(
                drivername="mysql+pymysql",
                username=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                host=os.getenv("DB_HOST"),
                port=int(os.getenv("DB_PORT", "3306")),
                database=os.getenv("DB_NAME"),
            )

        database_username = (
            os.getenv("DB_USERNAME")
            or os.getenv("DB_USER")
            or os.getenv("user")
        )
        database_password = os.getenv("DB_PASSWORD") or os.getenv("password")
        database_host = os.getenv("DB_HOST") or os.getenv("host")
        database_name = os.getenv("DB_NAME") or os.getenv("dbname")
        missing_settings = [
            name
            for name, value in (
                ("DB_USERNAME (ou DB_USER)", database_username),
                ("DB_PASSWORD", database_password),
                ("DB_HOST", database_host),
                ("DB_NAME", database_name),
            )
            if not value
        ]
        if missing_settings:
            raise ValueError(
                "Configure as variáveis PostgreSQL: "
                + ", ".join(missing_settings)
                + "."
            )
        if "://" in database_host or "/" in database_host:
            raise ValueError(
                "DB_HOST deve conter somente o hostname mostrado em "
                "Supabase → Connect → Transaction pooler."
            )
        return URL.create(
            drivername="postgresql+psycopg2",
            username=database_username,
            password=database_password,
            host=database_host,
            port=int(os.getenv("DB_PORT") or os.getenv("port", "6543")),
            database=database_name,
            query={"sslmode": os.getenv("DB_SSLMODE", "require")},
        )

    @staticmethod
    def get_engine_options():
        database_driver = Config.get_database_type()
        if database_driver == "sqlite":
            return {"connect_args": {"check_same_thread": False}}
        if database_driver == "mysql":
            ssl_options = {"check_hostname": True}
            ssl_ca = os.getenv("DB_SSL_CA")
            if ssl_ca:
                ssl_options["ca"] = ssl_ca
            return {"connect_args": {"ssl": ssl_options}}
        return {"pool_pre_ping": True}


Config.CURRENT_DATABASE = Config.get_database_type()
Config.SQLALCHEMY_DATABASE_URI = Config.get_uri()
Config.SQLALCHEMY_ENGINE_OPTIONS = Config.get_engine_options()
