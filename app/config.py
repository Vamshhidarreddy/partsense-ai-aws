from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://partsense:change-me@localhost:5432/partsense"
    llm_provider: str = "mock"
    embedding_provider: str = "local"
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "amazon.nova-lite-v1:0"
    bedrock_embedding_model_id: str = "amazon.titan-embed-text-v2:0"
    embedding_dimensions: int = 384
    local_embedding_model: str = "BAAI/bge-small-en-v1.5"
    retrieval_top_k: int = 5
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
