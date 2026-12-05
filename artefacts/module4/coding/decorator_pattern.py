class DataService:
    def access_data(self):
        return "Accessing protected information"


class LoggingDecorator:
    def __init__(self, service):
        self.service = service

    def access_data(self):
        print("AUDIT: Data access requested")
        return self.service.access_data()


class SecurityDecorator:
    def __init__(self, service, authorised):
        self.service = service
        self.authorised = authorised

    def access_data(self):
        if not self.authorised:
            raise PermissionError("Access denied")

        return self.service.access_data()


service = LoggingDecorator(
    SecurityDecorator(DataService(), authorised=True)
)

print(service.access_data())