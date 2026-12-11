from pydantic import BaseModel, HttpUrl

class WebhookInput(BaseModel):
    callback_url: HttpUrl
