"""
ScoutIQ — IBM watsonx.ai Granite Client Wrapper
Shared singleton used by all agents.
"""

import os
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.foundation_models.utils.enums import ModelTypes, DecodingMethods
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

WATSONX_APIKEY     = os.environ["WATSONX_APIKEY"]
WATSONX_URL        = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.environ["WATSONX_PROJECT_ID"]

# Default: IBM Granite 3 8B Instruct — balanced speed / quality
GRANITE_INSTRUCT   = "ibm/granite-3-8b-instruct"
# Heavyweight reasoning tasks
GRANITE_34B        = "ibm/granite-34b-code-instruct"


def get_granite_model(
    model_id: str = GRANITE_INSTRUCT,
    max_new_tokens: int = 1024,
    temperature: float = 0.3,
) -> ModelInference:
    """Return a configured IBM Granite ModelInference instance."""
    creds = Credentials(api_key=WATSONX_APIKEY, url=WATSONX_URL)
    params = {
        GenParams.MAX_NEW_TOKENS: max_new_tokens,
        GenParams.MIN_NEW_TOKENS: 10,
        GenParams.DECODING_METHOD: DecodingMethods.GREEDY,
        GenParams.TEMPERATURE: temperature,
        GenParams.STOP_SEQUENCES: ["</answer>", "\n\n---"],
    }
    return ModelInference(
        model_id=model_id,
        credentials=creds,
        project_id=WATSONX_PROJECT_ID,
        params=params,
    )


def get_embedding_model():
    """
    Return IBM Slate / Granite embedding model for pgvector ingestion.
    Uses ibm_watsonx_ai EmbedTextParamsMetaNames.
    """
    from ibm_watsonx_ai.foundation_models import Embeddings
    from ibm_watsonx_ai.foundation_models.utils.enums import EmbeddingTypes
    creds = Credentials(api_key=WATSONX_APIKEY, url=WATSONX_URL)
    return Embeddings(
        model_id=EmbeddingTypes.IBM_SLATE_125M_ENG,
        credentials=creds,
        project_id=WATSONX_PROJECT_ID,
    )
