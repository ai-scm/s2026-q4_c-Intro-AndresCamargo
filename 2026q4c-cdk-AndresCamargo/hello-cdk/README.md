# Assignment CDK Semilleros - Andrés Camargo

## Objetivo

Seguir el tutorial [Create your first AWS CDK app](https://docs.aws.amazon.com/cdk/v2/guide/hello-world.html) y modificarlo para crear, de forma automática, un bucket S3 con un archivo de texto que contenga `hola mundo`.

## ¿Qué es AWS CDK?

AWS Cloud Development Kit (CDK) permite definir infraestructura como código, en este caso con TypeScript. El código se convierte en una plantilla de CloudFormation, que crea los recursos en AWS.

```text
Código TypeScript -> cdk synth -> Plantilla -> cdk deploy -> CloudFormation -> Recursos
```

## Recursos creados

| Recurso | Descripción |
|---|---|
| Lambda `HelloWorldFunction` | Node.js 22, responde `Hello World!` |
| Function URL | URL para invocar la Lambda (sin autenticación, solo para el ejercicio) |
| Bucket S3 `HolaMundoBucket` | Almacena el archivo |
| `BucketDeployment` | Sube `hola.txt` con el contenido `hola mundo` |

La Lambda y el bucket son independientes entre sí.

## Estructura

```text
2026q4c-cdk-AndresCamargo/
├── README.md
├── evidencias/
└── hello-cdk/
    ├── bin/hello-cdk.ts         # Nombre del stack, cuenta y región
    └── lib/hello-cdk-stack.ts   # Definición de los recursos
```

## Código principal

Subida automática del archivo:

```typescript
const bucket = new s3.Bucket(this, 'HolaMundoBucket', {
  removalPolicy: cdk.RemovalPolicy.DESTROY,
  autoDeleteObjects: true,
});

new s3deploy.BucketDeployment(this, 'SubirHolaMundo', {
  sources: [s3deploy.Source.data('hola.txt', 'hola mundo')],
  destinationBucket: bucket,
});
```

- `removalPolicy` y `autoDeleteObjects` permiten vaciar y borrar el bucket al destruir el stack.
- `Source.data` genera el archivo a partir de un texto.

## Requisitos

- Node.js, AWS CLI y AWS CDK CLI
- Acceso a AWS configurado (`aws configure sso`)
- Cuenta y región con `cdk bootstrap` ya realizado

## Ejecución

```bash
cd hello-cdk
npm install
export AWS_PROFILE=<tu-perfil>
aws sso login
npm run build
cdk synth
cdk diff
cdk deploy
```

## Verificación

```bash
curl <URL-de-la-Lambda>
aws s3 ls s3://<nombre-del-bucket>/
aws s3 cp s3://<nombre-del-bucket>/hola.txt -
```

## Evidencias

### 1. Despliegue
![Despliegue](evidencias/01-deploy.png)

### 2. Respuesta de la Lambda
![Lambda](evidencias/02-lambda.png)

### 3. Archivo en S3 desde la terminal
![S3 terminal](evidencias/03-s3-terminal.png)

### 4. Recursos en CloudFormation
![CloudFormation](evidencias/04-cloudformation.png)

### 5. Archivo en la consola de S3
![S3 consola](evidencias/05-s3-consola.png)

## Limpieza

```bash
cdk destroy
```

## Lo que aprendí

- `cdk synth` convierte el código en una plantilla de CloudFormation sin crear recursos; `cdk deploy` usa la plantilla para crearlos o actualizarlos en AWS.
- CloudFormation muestra 18 recursos, más de los que escribí, porque el CDK agrega lo necesario para que funcionen: roles y políticas de IAM, funciones Lambda auxiliares para subir y borrar archivos, entre otros.