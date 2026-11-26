from decimal import Decimal
from uuid import uuid4

import pytest

from app.core.errors import ProductNotFoundError
from app.db.models import Category
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate
from app.services.product_service import ProductService


@pytest.fixture
def repo(mocker):
    return mocker.create_autospec(ProductRepository, instance=True)


@pytest.fixture
def categories(mocker):
    return mocker.create_autospec(CategoryRepository, instance=True)


@pytest.fixture
def service(repo, categories):
    return ProductService(repo, categories)


async def test_get_by_id_unknown_raises_not_found(service, repo):
    repo.get_by_id.return_value = None

    with pytest.raises(ProductNotFoundError):
        await service.get_by_id(uuid4())


async def test_create_with_a_category_asks_the_category_helper(service, repo, categories):
    beauty = Category(name="beauty")
    categories.get_or_create.return_value = beauty
    data = ProductCreate(title="Lip Gloss", price=Decimal("5.00"), stock=3, category="beauty")

    result = await service.create(data)

    categories.get_or_create.assert_awaited_once_with("beauty")
    saved = repo.add.await_args.args[0]
    assert saved.title == "Lip Gloss"
    assert saved.category is beauty
    assert result["category"] == "beauty"


async def test_create_without_a_category_never_asks_the_category_helper(service, repo, categories):
    data = ProductCreate(title="Lip Gloss", price=Decimal("5.00"), stock=3)

    await service.create(data)

    categories.get_or_create.assert_not_awaited()
    assert repo.add.await_args.args[0].category is None
