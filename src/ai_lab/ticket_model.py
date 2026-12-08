from pydantic import BaseModel, Field, ValidationError, field_validator


class SupportTicket(BaseModel):
    id: int
    email: str
    priority: int = Field(ge=1, le=5)
    tags: list[str]

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Invalid email address")
        return value


# Valid ticket
good_ticket = {
    "id": 101,
    "email": "employee@example.com",
    "priority": 3,
    "tags": ["hardware", "laptop"],
}

# Invalid ticket
bad_ticket = {"id": 102, "email": "invalid-email", "priority": 7, "tags": ["software"]}


print("VALID TICKET")
ticket = SupportTicket(**good_ticket)
print(ticket)

print("\nJSON OUTPUT")
print(ticket.model_dump_json(indent=2))

print("\nINVALID TICKET")
try:
    SupportTicket(**bad_ticket)
except ValidationError as error:
    print(error)
