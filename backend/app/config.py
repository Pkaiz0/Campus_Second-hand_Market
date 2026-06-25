"""应用配置 —— 从环境变量加载"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/campus_market"

    # JWT
    jwt_secret_key: str = "change-me-to-a-random-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440  # 24 小时

    # 阿里云 OSS
    oss_access_key_id: str = ""
    oss_access_key_secret: str = ""
    oss_endpoint: str = "oss-cn-hangzhou.aliyuncs.com"
    oss_bucket_name: str = "campus-market"

    # AI - MiMo
    mimo_api_key: str = ""

    # 上传限制
    max_upload_size_mb: int = 5
    allowed_image_types: list[str] = ["image/jpeg", "image/png", "image/webp"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
