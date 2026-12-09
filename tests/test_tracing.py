# SPDX-License-Identifier: GPL-2.0+

from unittest.mock import MagicMock, patch

from resultsdb.tracing import setup_tracing


def test_setup_tracing_merges_otel_resource_attributes(monkeypatch):
    monkeypatch.setenv("OTEL_RESOURCE_ATTRIBUTES", "deployment.environment.name=dev")
    app = MagicMock()
    app.config = {
        "OTEL_EXPORTER_OTLP_METRICS_ENDPOINT": "http://collector:4318/v1/traces",
        "OTEL_EXPORTER_SERVICE_NAME": "resultsdb",
    }

    with (
        patch("resultsdb.tracing.TracerProvider") as mock_provider,
        patch("resultsdb.tracing.OTLPSpanExporter"),
        patch("resultsdb.tracing.BatchSpanProcessor"),
        patch("resultsdb.tracing.FlaskInstrumentor"),
        patch("resultsdb.tracing.SQLAlchemyInstrumentor"),
        patch("resultsdb.tracing.trace.set_tracer_provider"),
    ):
        setup_tracing(app, engine=MagicMock())

    resource = mock_provider.call_args.kwargs["resource"]
    assert resource.attributes["service.name"] == "resultsdb"
    assert resource.attributes["deployment.environment.name"] == "dev"
