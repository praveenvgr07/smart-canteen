import logging

from sqlalchemy import Engine, text

logger = logging.getLogger(__name__)


def _column_exists(conn, table_name: str, column_name: str) -> bool:
    row = conn.execute(
        text(
            """
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = :table_name
              AND COLUMN_NAME = :column_name
            """
        ),
        {"table_name": table_name, "column_name": column_name},
    ).scalar()
    return bool(row)


def _index_exists(conn, table_name: str, index_name: str) -> bool:
    row = conn.execute(
        text(
            """
            SELECT COUNT(*)
            FROM information_schema.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = :table_name
              AND INDEX_NAME = :index_name
            """
        ),
        {"table_name": table_name, "index_name": index_name},
    ).scalar()
    return bool(row)


def _fk_exists(conn, table_name: str, constraint_name: str) -> bool:
    row = conn.execute(
        text(
            """
            SELECT COUNT(*)
            FROM information_schema.TABLE_CONSTRAINTS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = :table_name
              AND CONSTRAINT_NAME = :constraint_name
              AND CONSTRAINT_TYPE = 'FOREIGN KEY'
            """
        ),
        {"table_name": table_name, "constraint_name": constraint_name},
    ).scalar()
    return bool(row)


def ensure_schema(engine: Engine) -> None:
    """Safely apply additive, non-destructive schema updates and indexes."""
    with engine.begin() as conn:
        # 1. Create users table for authentication & RBAC
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT NOT NULL AUTO_INCREMENT,
                    username VARCHAR(50) NOT NULL,
                    email VARCHAR(150) NOT NULL,
                    full_name VARCHAR(120) NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    role ENUM('Admin','Canteen Manager','Staff','Customer') NOT NULL DEFAULT 'Customer',
                    is_active TINYINT(1) NOT NULL DEFAULT 1,
                    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id),
                    UNIQUE KEY uq_users_username (username),
                    UNIQUE KEY uq_users_email (email),
                    KEY idx_users_role (role)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
                """
            )
        )

        # 2. Add user_id to orders for customer ownership tracking (nullable for legacy orders)
        if not _column_exists(conn, "orders", "user_id"):
            conn.execute(text("ALTER TABLE orders ADD COLUMN user_id BIGINT NULL AFTER order_date"))

        if not _index_exists(conn, "orders", "idx_orders_user_id"):
            conn.execute(text("CREATE INDEX idx_orders_user_id ON orders (user_id)"))

        if not _fk_exists(conn, "orders", "fk_orders_user"):
            conn.execute(
                text(
                    "ALTER TABLE orders ADD CONSTRAINT fk_orders_user "
                    "FOREIGN KEY (user_id) REFERENCES users (user_id)"
                )
            )

        # 3. Performance indexes aligned with query patterns
        index_specs = [
            ("food_items", "idx_food_filter", "CREATE INDEX idx_food_filter ON food_items (food_category, cuisine, meal_slot, is_available)"),
            ("orders", "idx_orders_date", "CREATE INDEX idx_orders_date ON orders (order_date)"),
            ("orders", "idx_orders_status", "CREATE INDEX idx_orders_status ON orders (order_status)"),
            ("inventory_transactions", "idx_inv_tx_date", "CREATE INDEX idx_inv_tx_date ON inventory_transactions (transaction_date)"),
            ("inventory_transactions", "idx_inv_tx_type", "CREATE INDEX idx_inv_tx_type ON inventory_transactions (transaction_type)"),
            ("demand_forecasts", "idx_forecasts_date", "CREATE INDEX idx_forecasts_date ON demand_forecasts (forecast_date)"),
            ("actual_demand", "idx_actual_demand_date", "CREATE INDEX idx_actual_demand_date ON actual_demand (demand_date)"),
            ("expenses", "idx_expenses_date_cat", "CREATE INDEX idx_expenses_date_cat ON expenses (expense_date, expense_category)"),
            ("suppliers", "idx_suppliers_active", "CREATE INDEX idx_suppliers_active ON suppliers (is_active)"),
        ]

        for table_name, index_name, ddl in index_specs:
            if not _index_exists(conn, table_name, index_name):
                conn.execute(text(ddl))

    logger.info("Database schema verification completed successfully.")
