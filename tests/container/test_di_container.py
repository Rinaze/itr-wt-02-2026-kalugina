import pytest

from blog.container.di_container import DIContainer
from blog.container.fixtures import (
    CircularDependencyA,
    SomeClassDependingOnAnother,
    SomeClassWithDefault,
    SomeClassWithoutDependencies,
    SomeClassWithParameter,
    SomeClassWithStringAnnotation,
    SomeClassWithUnannotatedParameter,
)
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_throws_circular_dependency_instead_of_recursion_error() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match=r"Circular dependency: CircularDependencyA -> CircularDependencyB -> CircularDependencyA",
    ):
        container.get(CircularDependencyA)


def test_it_empties_resolution_stack_after_failed_get() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency"):
        container.get(CircularDependencyA)

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_has_returns_false_for_circular_dependency() -> None:
    container = DIContainer()

    assert container.has(CircularDependencyA) is False


def test_it_returns_same_object_for_singleton() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is container.get(UsersRepository)


def test_it_returns_different_objects_for_bind() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is not container.get(UsersRepository)


def test_it_has_returns_true_for_bound_interface() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.has(UsersRepository) is True


def test_it_has_returns_false_for_unresolvable_binding() -> None:
    container = DIContainer()
    # SomeClassWithUnannotatedParameter нельзя собрать: у параметра value нет аннотации.
    container.bind(UsersRepository, SomeClassWithUnannotatedParameter)

    assert container.has(UsersRepository) is False
