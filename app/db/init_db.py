
from sqlalchemy.orm import Session
from app.db.base import Base  # noqa
from app.db.session import engine
from app.models.category import Category

def init_db(db: Session):
    # Create all tables
    Base.metadata.create_all(bind=engine)

    # Add default categories if they don't exist
    default_categories = [
        "Food", "Travel", "Bills", "Groceries", "Entertainment",
        "Transportation", "Health", "Education", "Shopping", "Rent"
    ]

    for cat_name in default_categories:
        category = db.query(Category).filter(Category.name == cat_name, Category.is_default == True).first()
        if not category:
            db_category = Category(name=cat_name, is_default=True)
            db.add(db_category)
    db.commit()


