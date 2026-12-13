from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

resource = Resource.create(
    {
        "service.name": "helpdesk-agent",
        "service.version": "1.0.0",
        "deployment.environment": "local",
    }
)

provider = TracerProvider(resource=resource)

provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

trace.set_tracer_provider(provider)

tracer = trace.get_tracer("day17.helpdesk")


def run_tracing_test():
    with tracer.start_as_current_span("helpdesk.request") as request_span:
        request_span.set_attribute("agent.type", "helpdesk")
        request_span.set_attribute("request.id", "day17-test-001")

        with tracer.start_as_current_span("retrieval") as retrieval_span:
            retrieval_span.set_attribute("retrieval.method", "hybrid")
            retrieval_span.set_attribute("retrieval.documents", 5)

        with tracer.start_as_current_span("tool.execution") as tool_span:
            tool_span.set_attribute("tool.name", "check_ticket")
            tool_span.set_attribute("tool.status", "success")

        request_span.set_attribute("request.status", "success")


if __name__ == "__main__":
    run_tracing_test()
    provider.shutdown()
    print("\nDay 17 tracing smoke test completed.")
