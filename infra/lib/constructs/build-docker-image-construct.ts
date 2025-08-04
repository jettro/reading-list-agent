import * as cdk from 'aws-cdk-lib';
import {Construct} from 'constructs';
import * as ecrAssets from 'aws-cdk-lib/aws-ecr-assets';
import * as path from 'path';

export interface BuildDockerImageConstructProps extends cdk.StackProps {
    dockerAssetPath: string; // Optional: path to Dockerfile
}

export class BuildDockerImageConstruct extends Construct {
    public readonly imageUri?: string;

    constructor(scope: Construct, id: string, props: BuildDockerImageConstructProps) {
        super(scope, id);

        const asset = new ecrAssets.DockerImageAsset(this, 'DockerImageAsset', {
            directory: path.resolve(props.dockerAssetPath),
            platform: ecrAssets.Platform.LINUX_ARM64,
        });
        this.imageUri = asset.imageUri;
    }
}
