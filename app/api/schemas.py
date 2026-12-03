"""Request/response contracts.

The three *Request models below are the INPUT CONTRACT for the ML models: the website collects exactly
these fields, validates them, and forwards them as JSON to the matching Azure ML endpoint.
"""
from datetime import date

from pydantic import BaseModel, Field, model_validator

MIN_DATE = date(2013, 1, 1)  # first day in the Favorita data


class ForecastRequest(BaseModel):
    store_nbr: int = Field(ge=1, le=54)
    item_nbr: int | None = Field(None, ge=1)
    family: str | None = None
    start_date: date = Field(ge=MIN_DATE)
    horizon_days: int = Field(16, ge=1, le=16)
    on_promotion: bool = False

    @model_validator(mode="after")
    def item_or_family(self):
        if self.item_nbr is None and not self.family:
            raise ValueError("Choose a product family or enter an item number.")
        return self


class PromoImpactRequest(BaseModel):
    family: str
    store_type: str | None = Field(None, pattern="^[A-E]$")
    start_date: date = Field(ge=MIN_DATE)
    end_date: date

    @model_validator(mode="after")
    def ordered_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("The promotion end date must not be before the start date.")
        return self


class ProcurementRequest(BaseModel):
    store_nbr: int = Field(ge=1, le=54)
    item_nbr: int = Field(ge=1)
    order_date: date = Field(ge=MIN_DATE)
    stock_on_hand: float = Field(ge=0)
    on_order: float = Field(0, ge=0)
    lead_time_days: int = Field(ge=1, le=60)
    review_period_days: int = Field(7, ge=1, le=30)
    service_level: float = Field(0.95, ge=0.5, le=0.999)
    on_promotion: bool = False


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=600)
    history: list[dict] = []


class AskResponse(BaseModel):
    answer: str
    mode: str
    sql: dict | None = None
