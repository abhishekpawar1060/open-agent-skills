# Databases, tables, columns, indexes

There is no single official standard. Follow an existing team convention when
one exists and apply it consistently.

## General rules

- Use lowercase `snake_case` and ASCII identifiers.
- Avoid reserved words such as `user`, `order`, `group`, and `table`.
- Do not use spaces, hyphens, or type prefixes such as `tbl_`.
- Pick singular or plural table names and stay consistent. This repository
  recommends plural names.
- Avoid abbreviations unless universally understood.

## Objects

| Object | Pattern | Example |
| --- | --- | --- |
| Database | `<app>_<environment>` | `orders_prod` |
| Schema | domain name | `billing` |
| Table | plural noun | `customers`, `order_items` |
| Join table | both tables | `students_courses` |
| Column | descriptive noun | `first_name` |
| Primary key | `id` | `id` |
| Foreign key | `<singular_table>_id` | `customer_id` |
| Boolean | `is_` or `has_` prefix | `is_active` |
| Timestamp | `_at` suffix | `created_at` |
| Date | `_on` or `_date` suffix | `birth_date` |
| Primary key constraint | `pk_<table>` | `pk_customers` |
| Foreign key constraint | `fk_<table>_<reference>` | `fk_orders_customers` |
| Unique constraint | `uq_<table>_<columns>` | `uq_customers_email` |
| Check constraint | `ck_<table>_<rule>` | `ck_orders_total_positive` |
| Index | `idx_<table>_<columns>` | `idx_orders_customer_id` |

## Example

```sql
CREATE TABLE customers (
    id          BIGINT PRIMARY KEY,
    first_name  TEXT NOT NULL,
    email       TEXT NOT NULL,
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP NOT NULL,
    CONSTRAINT uq_customers_email UNIQUE (email)
);
```

## Platform notes

- Oracle traditionally uses uppercase identifiers and older length limits.
- SQL Server commonly uses PascalCase in .NET shops; consistency matters more
  than one universal style.
- Azure SQL server resource names follow Azure resource rules, separately from
  database object names.
