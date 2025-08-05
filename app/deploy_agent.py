"""
This script manages the deployment of Bedrock AgentCore runtimes. You can use it to create or update an agent runtime
named 'strands_agent'. It reads configuration from environment variables, checks for existing runtimes, and either
updates an existing runtime or creates a new one with the specified container URI and role ARN.
"""

import os
import logging
from typing import List

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv
from pydantic import BaseModel

logger = logging.getLogger()
logger.setLevel(logging.INFO)
# Sets the logging format and streams logs to stderr
logging.basicConfig(
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)

class AgentRuntime(BaseModel):
    agentRuntimeId: str
    agentRuntimeName: str
    agentRuntimeArn: str
    status: str
    agentRuntimeVersion: str

def list_agent_runtimes(client) -> List[AgentRuntime]:
    """
    List all agent runtimes in the specified AWS region.
    """
    try:
        response = client.list_agent_runtimes()
        if response['agentRuntimes']:
            logger.info(f"Found {len(response['agentRuntimes'])} agent runtimes.")
            agent_runtimes = [
                AgentRuntime(
                    agentRuntimeId=runtime['agentRuntimeId'],
                    agentRuntimeName=runtime['agentRuntimeName'],
                    agentRuntimeArn=runtime['agentRuntimeArn'],
                    status=runtime['status'],
                    agentRuntimeVersion=runtime['agentRuntimeVersion']
                ) for runtime in response['agentRuntimes']
            ]
        else:
            agent_runtimes = []
            logger.info("No agent runtimes found.")
        return agent_runtimes
    except Exception as e:
        logger.error(f"Error listing agent runtimes: {e}")
        return []

def log_agent_runtimes(agent_runtimes: List[AgentRuntime]):
    """
    Log the details of agent runtimes.
    :param agent_runtimes: List of AgentRuntime objects to log.
    :return: None
    """
    if not agent_runtimes:
        logger.info("No agent runtimes to log.")
        return

    for runtime in agent_runtimes:
        logger.info(f"ID: {runtime.agentRuntimeId}, Name: {runtime.agentRuntimeName}, "
                    f"ARN: {runtime.agentRuntimeArn}, Status: {runtime.status}, "
                    f"Version: {runtime.agentRuntimeVersion}")


def find_agent_by_name(agent_runtime_name: str, agent_runtimes: List[AgentRuntime]) -> AgentRuntime | None:
    """
    Find an agent runtime by its name from the list of agent runtimes. If not found, return None.
    :param agent_runtime_name: The name of the agent runtime to find.
    :param agent_runtimes: List of AgentRuntime objects.
    :return: AgentRuntime object if found, otherwise None.
    """
    return next(
        (agent for agent in agent_runtimes if agent.agentRuntimeName == agent_runtime_name), None)

def create_base_agent_runtime_config(container_uri: str, role_arn: str, aws_region: str) -> dict:
    return {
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


def create_agent_runtime(client, config: dict, agent_runtime_name: str) -> None:
    """
    Create a new agent runtime with the specified configuration and name.
    :param client: Boto3 client for Bedrock AgentCore Control.
    :param config: Configuration dictionary containing the agent runtime settings.
    :param agent_runtime_name: The name for the new agent runtime.
    :return: None
    """
    logger.info(f"Creating agent runtime {agent_runtime_name}")
    config["agentRuntimeName"] = agent_runtime_name
    try:
        response = client.create_agent_runtime(**config)
        logger.info(f"Agent Runtime created with ARN: {response['agentRuntimeArn']}")
        logger.info(f"Agent Runtime Version: {response['agentRuntimeVersion']}")
        logger.info(f"Status: {response['status']}")
    except ClientError as e:
        logger.error(f"Failed to create agent runtime: {e}")
        raise


def update_agent_runtime(client, config: dict, agent_runtime_id: str) -> None:
    """
    Update an existing agent runtime with the specified configuration.
    :param client: Boto3 client for Bedrock AgentCore Control.
    :param config: Configuration dictionary containing the agent runtime settings.
    :param agent_runtime_id: The ID of the agent runtime to update.
    :return: None
    """
    logger.info(f"Updating agent runtime with ID {agent_runtime_id}")
    config["agentRuntimeId"] = agent_runtime_id
    try:
        response = client.update_agent_runtime(**config)
        logger.info(f"Agent Runtime updated successfully!")
        logger.info(f"Updated Agent Runtime ARN: {response['agentRuntimeArn']}")
        logger.info(f"Agent Runtime Version: {response['agentRuntimeVersion']}")
        logger.info(f"Status: {response['status']}")
    except ClientError as e:
        logger.error(f"Failed to update agent runtime: {e}")
        raise


def main(update_or_create: bool = False):
    """
    Main function to deploy the Bedrock AgentCore runtime. It checks for existing runtimes and either updates
    an existing runtime or creates a new one based on the provided configuration.
    :param update_or_create: If True, will update an existing runtime if found, otherwise just list existing ones.
    :return: None
    """
    # load and verify environment variables
    container_uri = os.getenv('CONTAINER_URI')
    role_arn = os.getenv('ROLE_ARN')
    aws_region = os.getenv('AWS_REGION')

    if not container_uri or not role_arn or not aws_region:
        raise ValueError("Environment variables CONTAINER_URI, ROLE_ARN and AWS_REGION must be set.")

    # Initialize the Bedrock AgentCore Control client
    client = boto3.client('bedrock-agentcore-control', region_name=aws_region)
    agent_runtime_name = "strands_agent"
    agent_runtimes = list_agent_runtimes(client)
    log_agent_runtimes(agent_runtimes)

    existing_agent = find_agent_by_name(agent_runtime_name, agent_runtimes)

    if not update_or_create:
        logger.info(f"Not creating or updating and agent runtime, pass update_or_create:True to create or update .")
        return None

    config = create_base_agent_runtime_config(container_uri, role_arn, aws_region)
    if existing_agent:
        logger.info(f"Found existing agent runtime: {existing_agent.agentRuntimeName} with ARN: {existing_agent.agentRuntimeArn}")
        update_agent_runtime(client, config, existing_agent.agentRuntimeId)
    else:
        logger.info(f"No existing agent runtime found with name {agent_runtime_name}. Creating a new one.")
        create_agent_runtime(client, config, agent_runtime_name)


if __name__ == "__main__":
    load_dotenv()

    main()