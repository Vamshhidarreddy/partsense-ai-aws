from app.config import settings
SYSTEM = ("You are PartSense AI, an automotive technical-document assistant. "
"Answer only from supplied evidence and cite passages as [S1], [S2]. "
"If evidence is insufficient, say so and recommend qualified human review. "
"Never invent part compatibility, torque values or safety procedures.")
def generate(prompt: str) -> str:
    if settings.llm_provider == "mock":
        return "MOCK MODE: provider connectivity only. Configure Bedrock for real generation."
    if settings.llm_provider != "bedrock":
        raise ValueError("LLM_PROVIDER must be mock or bedrock")
    import boto3
    client=boto3.client("bedrock-runtime",region_name=settings.aws_region)
    response=client.converse(modelId=settings.bedrock_model_id,
        system=[{"text":SYSTEM}],
        messages=[{"role":"user","content":[{"text":prompt}]}],
        inferenceConfig={"maxTokens":700,"temperature":0.1})
    return "".join(p.get("text","") for p in response["output"]["message"]["content"])
