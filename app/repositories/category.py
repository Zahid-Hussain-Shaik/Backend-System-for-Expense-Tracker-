
from sqlalchemy.orm import Session
from app.models.category import Category
from app.schemas.category import CategoryCreate

class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_category_by_name(self, name: str, owner_id: int | None = None) -> Category | None:
        if owner_id:
            return self.db.query(Category).filter(Category.name == name, Category.owner_id == owner_id).first()
        return self.db.query(Category).filter(Category.name == name, Category.is_default == True).first()

    def get_category_by_id(self, category_id: int) -> Category | None:
        return self.db.query(Category).filter(Category.id == category_id).first()

    def create_category(self, category: CategoryCreate, owner_id: int | None = None, is_default: bool = False) -> Category:
        db_category = Category(name=category.name, owner_id=owner_id, is_default=is_default)
        self.db.add(db_category)
        self.db.commit()
        self.db.refresh(db_category)
        return db_category

    def get_all_categories(self, owner_id: int) -> list[Category]:
        return self.db.query(Category).filter(
            (Category.owner_id == owner_id) | (Category.is_default == True)
        ).all()

    def delete_category(self, category: Category):
        self.db.delete(category)
        self.db.commit()
