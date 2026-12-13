"""Day 17 - Trace the actual Day 14 helpdesk agent."""

import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path

from opentelemetry.trace import Status, StatusCode

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from day17_llmops.observability.tracing_setup import tracer  # noqa: E402

# Load Day 14 agent from its numbered folder.
AGENT_PATH = (
    ROOT / "day14_agent_development" / "04_helpdesk_agent" / "helpdesk_agent.py"
)

spec = importlib.util.spec_from_file_location(
    "day14_helpdesk_agent",
    AGENT_PATH,
)

helpdesk_agent = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = helpdesk_agent
spec.loader.exec_module(helpdesk_agent)


async def traced_helpdesk_request(request: str, approved: bool = False):
    """Trace agent processing and actual tool execution."""

    request_id = str(uuid.uuid4())

    with tracer.start_as_current_span("helpdesk.request") as request_span:
        request_span.set_attribute("request.id", request_id)
        request_span.set_attribute("agent.type", "rule-based-helpdesk")

        try:
            with tracer.start_as_current_span("agent.execution") as agent_span:
                text = request.lower()

                if "ticket" in text and any(
                    word in text for word in ["check", "status", "track"]
                ):
                    tool_name = "check_ticket"
                    ticket_id = next(
                        (
                            word.strip(".,?!")
                            for word in request.split()
                            if word.strip(".,?!").isdigit()
                        ),
                        "",
                    )
                    tool_input = helpdesk_agent.CheckTicketInput(ticket_id=ticket_id)

                elif any(word in text for word in ["create ticket", "raise ticket"]):
                    tool_name = "create_ticket"
                    tool_input = helpdesk_agent.CreateTicketInput(
                        issue="General IT support request",
                        category="Other",
                    )

                elif "reset" in text and "password" in text:
                    tool_name = "reset_password"
                    tool_input = helpdesk_agent.ResetPasswordInput(
                        username="balaji@example.com"
                    )

                else:
                    tool_name = "unsupported"
                    tool_input = None

                agent_span.set_attribute("tool.name", tool_name)
                request_span.set_attribute("tool.name", tool_name)

                if tool_input is None:
                    result = "I could not identify a suitable action. Please clarify."
                    request_span.set_attribute("request.status", "unsupported")
                    return result

                with tracer.start_as_current_span("tool.execution") as tool_span:
                    tool_span.set_attribute("tool.name", tool_name)
                    tool_span.set_attribute(
                        "tool.permission",
                        helpdesk_agent.TOOL_PERMISSIONS[tool_name],
                    )

                    result = await helpdesk_agent.execute_with_timeout(
                        tool_name,
                        tool_input,
                        approved,
                    )

                    success = not result.startswith("Error:")

                    tool_span.set_attribute(
                        "tool.status",
                        "success" if success else "error",
                    )

                    request_span.set_attribute(
                        "request.status",
                        "success" if success else "error",
                    )

                    if not success:
                        tool_span.set_status(Status(StatusCode.ERROR, result))
                        request_span.set_status(Status(StatusCode.ERROR, result))

                    return result

        except Exception as exc:
            request_span.set_attribute("request.status", "error")
            request_span.record_exception(exc)
            request_span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise


async def main():
    result = await traced_helpdesk_request("Check ticket 1042")
    print("\nFinal traced response:", result)


if __name__ == "__main__":
    asyncio.run(main())
