import os

import boto3
from dotenv import load_dotenv

load_dotenv()

container_uri = os.getenv('CONTAINER_URI')
role_arn = os.getenv('ROLE_ARN')
aws_region = os.getenv('AWS_REGION')

if not container_uri or not role_arn or not aws_region:
    raise ValueError("Environment variables CONTAINER_URI, ROLE_ARN and AWS_REGION must be set.")

client = boto3.client('bedrock-agentcore-control', region_name=aws_region)

response = client.list_agent_runtimes()
if response['agentRuntimes']:
    print("Existing Agent Runtimes:")
    for agent in response['agentRuntimes']:
        print(agent)
        print(f"ID: {agent['agentRuntimeId']},Name: {agent['agentRuntimeName']}, ARN: {agent['agentRuntimeArn']}, Status: {agent['status']}, Version: {agent['agentRuntimeVersion']}")

    existing_agent = next(
        (agent for agent in response['agentRuntimes'] if agent['agentRuntimeName'] == 'strands_agent'), None)

    config = {
        "agentRuntimeArtifact": {
                'containerConfiguration': {
                    'containerUri': container_uri,
                }
        },
        "environmentVariables": {
            'MODEL_ID': 'eu.amazon.nova-lite-v1:0',
            'REGION_NAME': aws_region,
        },
        "networkConfiguration": {
            "networkMode": "PUBLIC"
        },
        "roleArn": role_arn,
    }
    if existing_agent:
        print(f"Found existing agent runtime with name 'strands_agent'.")

        config["agentRuntimeId"] = existing_agent['agentRuntimeId']
        response = client.update_agent_runtime(**config)

        print(f"Agent Runtime updated successfully!")
        print(f"Updated Agent Runtime ARN: {response['agentRuntimeArn']}")
        print(f"Agent Runtime Version: {response['agentRuntimeVersion']}")
        print(f"Status: {response['status']}")
    else:
        print(f"About to create a new agent runtime with name 'strands_agent'.")

        config["agentRuntimeName"] = "strands_agent"
        response = client.create_agent_runtime(**config)

        print(f"Agent Runtime created successfully!")
        print(f"Agent Runtime ARN: {response['agentRuntimeArn']}")
        print(f"Status: {response['status']}")
