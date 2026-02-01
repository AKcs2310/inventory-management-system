import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import Session

from models import Product

# Load environment variables from .env
load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL, echo=False)


def fetch_all_products():
    print("\n📦 Current Products:")
    with Session(engine) as session:
        products = session.execute(select(Product)).scalars().all()
        for p in products:
            print(
                f"{p.product_name} | Price: {p.price} | Qty: {p.quantity} | Desc: {p.description}"
            )


def bulk_price_update(category_id):
    print("\n💰 Applying 10% price increase to category:", category_id)

    try:
        with Session(engine) as session:
            # Transaction block (ACID-compliant)
            with session.begin():
                stmt = (
                    update(Product)
                    .where(Product.category_id == category_id)
                    .values(price=Product.price * 1.10)
                )
                result = session.execute(stmt)

                if result.rowcount == 0:
                    raise Exception("No products found for this category")

        print("✅ Transaction committed successfully")

    except Exception as e:
        print("❌ Transaction failed. Rolling back.")
        print("Reason:", e)


if __name__ == "__main__":
    fetch_all_products()

    category = input("\nEnter Category UUID to apply 10% price increase: ")
    bulk_price_update(category)

    fetch_all_products()

