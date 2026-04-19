
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.category import CategoryRepository
from app.schemas.category import CategoryCreate
from app.models.user import User

class CategoryService:
    def __init__(self, db: Session):
        self.category_repo = CategoryRepository(db)

    def create_user_category(self, category_create: CategoryCreate, user: User):
        existing_category = self.category_repo.get_category_by_name(category_create.name, user.id)
        if existing_category:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category with this name already exists for the user")
        return self.category_repo.create_category(category_create, owner_id=user.id)

    def get_all_user_categories(self, user: User):
        return self.category_repo.get_all_categories(user.id)

    def delete_user_category(self, category_id: int, user: User):
        category = self.category_repo.get_category_by_id(category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if category.owner_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this category")
        if category.is_default:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete default categories")
        self.category_repo.delete_category(category)
