import logging
import os

import boto3
import json
from dotenv import load_dotenv

logger = logging.getLogger()
logger.setLevel(logging.INFO)
# Sets the logging format and streams logs to stderr
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)


def main():
    """
    Main function to invoke the agent and print the response.
    """
    aws_region = os.getenv('AWS_REGION')
    agent_runtime_arn = os.getenv('AWS_AGENT_RUNTIME_ARN')

    if not aws_region or not agent_runtime_arn:
        raise ValueError("Environment variables AWS_REGION and AWS_AGENT_RUNTIME_ARN must be set.")

    agent_core_client = boto3.client('bedrock-agentcore', region_name=aws_region)
    payload = json.dumps({
        "input": {"prompt": "Explain machine learning in simple terms"}
    })

    response = agent_core_client.invoke_agent_runtime(
        agentRuntimeArn=agent_runtime_arn,
        runtimeSessionId='dfmeoagmreaklgmrkleafremoigrmtesogmtrskhmtkrlshmt',  # Must be 33+ chars
        payload=payload,
        qualifier="DEFAULT"
    )

    response_body = response['response'].read()
    response_data = json.loads(response_body)
    print("Agent Response:", response_data['output']['message']['content'][0]['text'])


if __name__ == "__main__":
    load_dotenv()

    main()