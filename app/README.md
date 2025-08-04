# Setting up the project

You can find some of the required documentaton here: [AWS Getting started with AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html)

Beware that I had to make some changes to the code to make it work with the latest version of AgentCore.

## Running everything through Docker

```bash
# Initialise Docker Buildx to build multi-platform images
docker buildx create --use

# Build the Docker image for the agent
docker buildx build --platform linux/arm64 -t reading-list-agent:arm64 --load .

# Configure AWS credentials to use on the command line
eval $(aws configure export-credentials --profile default --format env)

# Now you can run the agent in a Docker container
docker run --platform linux/arm64 -p 8080:8080 \
  -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
  -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
  -e AWS_SESSION_TOKEN="$AWS_SESSION_TOKEN" \
  -e AWS_REGION="$AWS_REGION" \
  reading-list-agent:arm64

# Test the image by sending a request to the agent
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "input": {"prompt": "Who am I, that is the question?"}
  }'
```
