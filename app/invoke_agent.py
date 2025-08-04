import os

import boto3
import json
from dotenv import load_dotenv

load_dotenv()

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
print("Agent Response:", response_data)