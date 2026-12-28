class SomeClassWithoutDependencies:
    pass


class SomeClassWithParameter:
    def __init__(self, value: int) -> None:
        self.value = value


class SomeClassDependingOnAnother:
    def __init__(self, one: SomeClassWithoutDependencies, two: SomeClassWithParameter) -> None:
        self.one = one
        self.two = two


class SomeClassWithStringAnnotation:
    def __init__(self, dependency: "SomeClassWithoutDependencies") -> None:
        self.dependency = dependency


class SomeClassWithDefault:
    def __init__(self, value: int = 5) -> None:
        self.value = value


class CircularDependencyA:
    def __init__(self, b: "CircularDependencyB") -> None:
        self.b = b


class CircularDependencyB:
    def __init__(self, a: CircularDependencyA) -> None:
        self.a = a


class SomeClassWithUnannotatedParameter:
    def __init__(self, value) -> None:
        self.value = value
