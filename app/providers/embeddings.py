from functools import lru_cache
from app.config import settings
@lru_cache(maxsize=1)
def local_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.local_embedding_model, device="cpu")
def embed_texts(texts: list[str]) -> list[list[float]]:
    if settings.embedding_provider == "local":
        arr = local_model().encode(texts, normalize_embeddings=True)
        return [x.astype(float).tolist() for x in arr]
    if settings.embedding_provider == "bedrock":
        import boto3, json
        client = boto3.client("bedrock-runtime", region_name=settings.aws_region)
        result=[]
        for value in texts:
            body=json.dumps({"inputText":value,"dimensions":settings.embedding_dimensions})
            response=client.invoke_model(modelId=settings.bedrock_embedding_model_id,
                body=body,contentType="application/json",accept="application/json")
            result.append(json.loads(response["body"].read())["embedding"])
        return result
    raise ValueError("EMBEDDING_PROVIDER must be local or bedrock")
