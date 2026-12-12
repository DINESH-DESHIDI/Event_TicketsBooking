from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "event_ticket_booking"
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    cors_origins: str = (
        "http://localhost:5172,http://127.0.0.1:5172,"
        "http://localhost:5173,http://127.0.0.1:5173,"
        "https://event-tickets-booking-alpha.vercel.app,"
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
