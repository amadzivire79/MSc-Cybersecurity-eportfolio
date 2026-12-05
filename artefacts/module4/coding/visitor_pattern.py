class NetworkEvent:
    def __init__(self, severity):
        self.severity = severity

    def accept(self, visitor):
        return visitor.visit_network(self)


class LoginEvent:
    def __init__(self, attempts):
        self.attempts = attempts

    def accept(self, visitor):
        return visitor.visit_login(self)


class RiskVisitor:
    def visit_network(self, event):
        return f"Network severity: {event.severity}"

    def visit_login(self, event):
        if event.attempts >= 5:
            return "Potential brute-force activity"

        return "Normal login activity"


events = [
    NetworkEvent("High"),
    LoginEvent(7)
]

visitor = RiskVisitor()

for event in events:
    print(event.accept(visitor))