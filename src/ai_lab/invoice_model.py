from pydantic import BaseModel, Field


class ExtractedInvoice(BaseModel):
    invoice_number: str = Field(description="Invoice reference number")
    vendor_name: str = Field(description="Name of the vendor")
    invoice_date: str = Field(description="Invoice date in YYYY-MM-DD format")
    currency: str = Field(description="Three-letter currency code")
    total_amount: float = Field(gt=0, description="Total invoice amount")
