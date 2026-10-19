"""Prepare isolated ARM adaptation; preserve imported source bytes."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'experiments/local-benchmark/coroot-cycle5'
SOURCE=ROOT/'experiments/external/coroot-cycle5-candidate-v1/services'
OUT=ROOT/'experiments/runs/cycle5-iteration17-coroot-v1'


def main():
    OUT.mkdir(exist_ok=False)
    (OUT/'telemetry').mkdir()
    old=json.loads((ROOT/'experiments/local-benchmark/otel-demo-v2/compose.locked.json').read_text())['services']
    env=dict(OTEL_EXPORTER_OTLP_ENDPOINT='http://collector:4317',OTEL_EXPORTER_OTLP_INSECURE='true',
        OTEL_EXPORTER_OTLP_PROTOCOL='grpc',OTEL_METRIC_EXPORT_INTERVAL='5000',
        OTEL_LOGS_EXPORTER='otlp',OTEL_TRACES_EXPORTER='otlp',OTEL_METRICS_EXPORTER='otlp')
    services={
        'postgres':dict(image=old['postgresql']['image'],environment=dict(POSTGRES_PASSWORD='local-public-lab',
            POSTGRES_DB='products'),volumes=['data:/var/lib/postgresql/data'],mem_limit='512m',cpus=0.5),
        'collector':dict(image=old['otel-collector']['image'],user='0:0',
            command=['--config=/etc/otelcol/config.yaml'],volumes=[f'{LAB}/collector.yaml:/etc/otelcol/config.yaml:ro',
            f'{OUT}/telemetry:/capture'],mem_limit='512m',cpus=0.5)}
    for service in ('product-catalog','recommendation-service','api-gateway'):
        settings=dict(image='aria-coroot/'+service+':cycle5-17',
            build=dict(context=str(SOURCE/service),dockerfile=str(LAB/'Go.Dockerfile') if service!='api-gateway' else 'Dockerfile'),
            environment={**env,'OTEL_SERVICE_NAME':service,'OTEL_RESOURCE_ATTRIBUTES':'service.version=585c45a7bffdcfe5398776c171aad6ddac869931'},
            mem_limit='768m',cpus=0.5 if service=='recommendation-service' else 1)
        if service=='product-catalog':settings['environment'].update(DATABASE_URL='postgres://postgres:local-public-lab@postgres:5432/products?sslmode=disable&application_name=catalog',RECOMMENDATION_SERVICE_ADDR='recommendation-service:9000')
        if service=='api-gateway':settings['ports']=['127.0.0.1:18089:8080']
        services[service]=settings
    spec=dict(name='aria-coroot-c5',services=services,volumes={'data':{}})
    (LAB/'compose.json').write_text(json.dumps(spec,indent=2)+'\n')
    (OUT/'compose.json').write_text(json.dumps(spec,indent=2)+'\n')
    print(OUT)


if __name__=='__main__':main()
