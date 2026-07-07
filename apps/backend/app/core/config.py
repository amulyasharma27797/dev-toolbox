from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Dev Toolbox API"
    database_url: str = "postgresql://devtoolbox:change_me_in_production@localhost:5432/devtoolbox"
    test_database_url: str = (
        "postgresql://devtoolbox:change_me_in_production@localhost:5432/devtoolbox_test"
    )

    jwt_secret: str = "change_me_use_openssl_rand_hex_32"
    jwt_access_expire_minutes: int = 15
    jwt_refresh_expire_days: int = 7

    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
