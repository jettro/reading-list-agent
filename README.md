# Reading List Agent

Welcome to the Reading List Agent project! This repository contains an intelligent agent designed to help you manage and maintain your personal reading list.

## Features
- Add, update, and remove books/articles from your reading list
- Deployable as a containerized service
- Infrastructure as Code using AWS CDK

## Project Structure
```
├── app/                # Python application code
│   ├── main.py         # Main entry point for the agent
│   ├── deploy_agent.py # Deployment script
│   ├── Dockerfile      # Container configuration
│   └── ...
├── infra/              # Infrastructure as Code (AWS CDK)
│   ├── bin/            # CDK app entry point
│   ├── lib/            # CDK stack and constructs
│   └── ...
├── README.md           # Project documentation
```

## Getting Started
### Prerequisites
- Python 3.12+
- Node.js & npm (for CDK)
- AWS CLI configured (for deployment)

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/reading-list-agent.git
   cd reading-list-agent
   ```
2. Install Python dependencies:
   ```bash
   cd app
   uv sync
   ```
3. Install CDK dependencies:
   ```bash
   cd ../infra
   npm install
   ```

### Usage
- **Run the agent locally:**
  ```bash
  cd app
  python main.py
  ```
- **Deploy with Docker:**
  ```bash
  cd app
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
- **Deploy to AWS using CDK:**
  ```bash
  cd infra
  npx cdk deploy
  ```

## Contributing
Contributions are welcome! Please open issues or submit pull requests for improvements and new features.

## License
This project is licensed under the MIT License.

## Contact
For questions or support, please open an issue.
