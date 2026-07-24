from dataclasses import dataclass

from app.schemas import AlertChannel, AlertRequest


@dataclass(frozen=True)
class AlertDispatchResult:
    delivered: bool
    provider: str
    message: str


class AlertProvider:
    channel: AlertChannel

    def send(self, alert: AlertRequest, message: str) -> AlertDispatchResult:
        raise NotImplementedError


class EmailAlertProvider(AlertProvider):
    channel = AlertChannel.email

    def send(self, alert: AlertRequest, message: str) -> AlertDispatchResult:
        return AlertDispatchResult(True, "email", f"queued email to {alert.target}: {message}")


class TelegramAlertProvider(AlertProvider):
    channel = AlertChannel.telegram

    def send(self, alert: AlertRequest, message: str) -> AlertDispatchResult:
        return AlertDispatchResult(True, "telegram", f"queued telegram to {alert.target}: {message}")


class WebhookAlertProvider(AlertProvider):
    channel = AlertChannel.webhook

    def send(self, alert: AlertRequest, message: str) -> AlertDispatchResult:
        return AlertDispatchResult(True, "webhook", f"queued webhook to {alert.target}: {message}")


PROVIDERS: dict[AlertChannel, AlertProvider] = {
    AlertChannel.email: EmailAlertProvider(),
    AlertChannel.telegram: TelegramAlertProvider(),
    AlertChannel.webhook: WebhookAlertProvider(),
}


def dispatch_alert(alert: AlertRequest, message: str) -> AlertDispatchResult:
    provider = PROVIDERS[alert.channel]
    return provider.send(alert, message)
