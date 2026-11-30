import * as cdk from 'aws-cdk-lib';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as s3deploy from 'aws-cdk-lib/aws-s3-deployment';
import { Construct } from 'constructs';
import * as lambda from 'aws-cdk-lib/aws-lambda';

export class HelloCdkStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // 1. Función Lambda
    const myFunction = new lambda.Function(this, 'HelloWorldFunction', {
      runtime: lambda.Runtime.NODEJS_22_X,
      handler: 'index.handler',
      code: lambda.Code.fromInline(`
        exports.handler = async function(event) {
          return {
            statusCode: 200,
            body: JSON.stringify('Hello World!'),
          };
        };
      `),
    });

    // 2. URL para invocarla desde internet
    const myFunctionUrl = myFunction.addFunctionUrl({
      authType: lambda.FunctionUrlAuthType.NONE,
    });

    // 3. Mostrar la URL al terminar el despliegue
    new cdk.CfnOutput(this, 'myFunctionUrlOutput', {
      value: myFunctionUrl.url,
    });
    // 4. Bucket S3
    const bucket = new s3.Bucket(this, 'HolaMundoBucket', {
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });

    // 5. Subir automáticamente el archivo de texto
    new s3deploy.BucketDeployment(this, 'SubirHolaMundo', {
      sources: [s3deploy.Source.data('hola.txt', 'hola mundo')],
      destinationBucket: bucket,
    });

    // 6. Mostrar el nombre del bucket
    new cdk.CfnOutput(this, 'BucketName', {
      value: bucket.bucketName,
    });

  }
}