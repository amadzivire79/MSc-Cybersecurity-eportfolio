from abc import ABC, abstractmethod


class AIServiceFactory(ABC):
    @abstractmethod
    def create_model(self):
        pass

    @abstractmethod
    def create_preprocessor(self):
        pass


class LocalModel:
    def predict(self, data):
        return f"Local analysis: {data}"


class LocalPreprocessor:
    def process(self, data):
        return data.strip().lower()


class CloudModel:
    def predict(self, data):
        return f"Simulated cloud analysis: {data}"


class CloudPreprocessor:
    def process(self, data):
        return data.strip()


class LocalAIFactory(AIServiceFactory):
    def create_model(self):
        return LocalModel()

    def create_preprocessor(self):
        return LocalPreprocessor()


class CloudAIFactory(AIServiceFactory):
    def create_model(self):
        return CloudModel()

    def create_preprocessor(self):
        return CloudPreprocessor()


def analyse(factory, data):
    preprocessor = factory.create_preprocessor()
    model = factory.create_model()

    return model.predict(preprocessor.process(data))


print(analyse(LocalAIFactory(), " Suspicious Traffic "))
print(analyse(CloudAIFactory(), " Suspicious Traffic "))