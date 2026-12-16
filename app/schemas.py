from pydantic import BaseModel, Field
class UserFeatures(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    days_since_last_session: int = Field(ge=0, le=365)
    sessions_last_30d: int = Field(ge=0, le=1000)
    feature_usage_ratio: float = Field(ge=0, le=1)
    support_tickets_90d: int = Field(ge=0, le=100)
    failed_payments_90d: int = Field(ge=0, le=20)
    subscription_months: int = Field(ge=0, le=240)
    plan_type: str = Field(pattern="^(basic|standard|premium)$")
