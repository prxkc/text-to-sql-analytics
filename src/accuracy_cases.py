"""Canonical accuracy benchmark questions and expected SQL."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AccuracyCase:
    category: str
    question: str
    expected_sql: str


ACCURACY_CASES: list[AccuracyCase] = [
    AccuracyCase(
        category="simple",
        question="How many products are currently not discontinued?",
        expected_sql=(
            "SELECT COUNT(*) AS product_count FROM products "
            "WHERE discontinued = 0"
        ),
    ),
    AccuracyCase(
        category="simple",
        question="List all customers from Germany",
        expected_sql=(
            "SELECT customer_id, company_name FROM customers "
            "WHERE country = 'Germany' ORDER BY customer_id"
        ),
    ),
    AccuracyCase(
        category="simple",
        question="What is the unit price of the most expensive product?",
        expected_sql=(
            "SELECT unit_price FROM products ORDER BY unit_price DESC LIMIT 1"
        ),
    ),
    AccuracyCase(
        category="simple",
        question="Show all orders shipped in 1997",
        expected_sql=(
            "SELECT order_id, shipped_date FROM orders "
            "WHERE shipped_date >= '1997-01-01' AND shipped_date < '1998-01-01' "
            "ORDER BY order_id"
        ),
    ),
    AccuracyCase(
        category="simple",
        question="Which employee has the job title 'Sales Representative'?",
        expected_sql=(
            "SELECT employee_id, first_name, last_name FROM employees "
            "WHERE title = 'Sales Representative' ORDER BY employee_id"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="What is the total revenue per product category?",
        expected_sql=(
            "SELECT c.category_name, "
            "ROUND(SUM(od.unit_price * od.quantity * (1 - od.discount)), 2) AS total_revenue "
            "FROM order_details od "
            "JOIN products p ON p.product_id = od.product_id "
            "JOIN categories c ON c.category_id = p.category_id "
            "GROUP BY c.category_name "
            "ORDER BY total_revenue DESC"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Which employee has processed the most orders?",
        expected_sql=(
            "SELECT e.employee_id, e.first_name, e.last_name, COUNT(o.order_id) AS order_count "
            "FROM employees e "
            "JOIN orders o ON o.employee_id = e.employee_id "
            "GROUP BY e.employee_id, e.first_name, e.last_name "
            "ORDER BY order_count DESC, e.employee_id "
            "LIMIT 1"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Show monthly sales trends for 1997",
        expected_sql=(
            "SELECT SUBSTR(o.order_date, 1, 7) AS sales_month, "
            "ROUND(SUM(od.unit_price * od.quantity * (1 - od.discount)), 2) AS total_sales "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "WHERE o.order_date >= '1997-01-01' AND o.order_date < '1998-01-01' "
            "GROUP BY sales_month "
            "ORDER BY sales_month"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="List the top 5 customers by total order value",
        expected_sql=(
            "SELECT c.customer_id, c.company_name, "
            "ROUND(SUM(od.unit_price * od.quantity * (1 - od.discount)), 2) AS total_value "
            "FROM customers c "
            "JOIN orders o ON o.customer_id = c.customer_id "
            "JOIN order_details od ON od.order_id = o.order_id "
            "GROUP BY c.customer_id, c.company_name "
            "ORDER BY total_value DESC "
            "LIMIT 5"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="What is the average order value by country?",
        expected_sql=(
            "SELECT ship_country, ROUND(AVG(order_total), 2) AS avg_order_value "
            "FROM ("
            "SELECT o.order_id, o.ship_country, "
            "SUM(od.unit_price * od.quantity * (1 - od.discount)) AS order_total "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "GROUP BY o.order_id, o.ship_country"
            ") order_values "
            "GROUP BY ship_country "
            "ORDER BY avg_order_value DESC"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Which products are out of stock but not discontinued?",
        expected_sql=(
            "SELECT product_id, product_name FROM products "
            "WHERE units_in_stock = 0 AND discontinued = 0 "
            "ORDER BY product_id"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Show the number of orders per shipper company",
        expected_sql=(
            "SELECT s.company_name, COUNT(o.order_id) AS order_count "
            "FROM shippers s "
            "LEFT JOIN orders o ON o.ship_via = s.shipper_id "
            "GROUP BY s.company_name "
            "ORDER BY order_count DESC, s.company_name"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="What is the revenue contribution of each supplier?",
        expected_sql=(
            "SELECT s.supplier_id, s.company_name, "
            "ROUND(SUM(od.unit_price * od.quantity * (1 - od.discount)), 2) AS total_revenue "
            "FROM suppliers s "
            "JOIN products p ON p.supplier_id = s.supplier_id "
            "JOIN order_details od ON od.product_id = p.product_id "
            "GROUP BY s.supplier_id, s.company_name "
            "ORDER BY total_revenue DESC"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Find customers who placed orders in every quarter of 1997",
        expected_sql=(
            "SELECT o.customer_id "
            "FROM orders o "
            "WHERE o.order_date >= '1997-01-01' AND o.order_date < '1998-01-01' "
            "GROUP BY o.customer_id "
            "HAVING COUNT(DISTINCT ((CAST(SUBSTR(o.order_date, 6, 2) AS INTEGER) - 1) / 3 + 1)) = 4 "
            "ORDER BY o.customer_id"
        ),
    ),
    AccuracyCase(
        category="intermediate",
        question="Calculate average delivery time by shipping company",
        expected_sql=(
            "SELECT s.company_name, "
            "ROUND(AVG(julianday(o.shipped_date) - julianday(o.order_date)), 2) AS avg_delivery_days "
            "FROM orders o "
            "JOIN shippers s ON s.shipper_id = o.ship_via "
            "WHERE o.shipped_date IS NOT NULL "
            "GROUP BY s.company_name "
            "ORDER BY avg_delivery_days"
        ),
    ),
    AccuracyCase(
        category="complex",
        question="What is the average order value by customer, sorted by their total lifetime value?",
        expected_sql=(
            "WITH order_totals AS ("
            "SELECT o.order_id, o.customer_id, "
            "SUM(od.unit_price * od.quantity * (1 - od.discount)) AS order_total "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "GROUP BY o.order_id, o.customer_id"
            "), customer_totals AS ("
            "SELECT c.customer_id, c.company_name, "
            "AVG(ot.order_total) AS avg_order_value, "
            "SUM(ot.order_total) AS lifetime_value "
            "FROM customers c "
            "JOIN order_totals ot ON ot.customer_id = c.customer_id "
            "GROUP BY c.customer_id, c.company_name"
            ") "
            "SELECT customer_id, company_name, ROUND(avg_order_value, 2) AS avg_order_value, "
            "ROUND(lifetime_value, 2) AS lifetime_value "
            "FROM customer_totals "
            "ORDER BY lifetime_value DESC"
        ),
    ),
    AccuracyCase(
        category="complex",
        question="Which products have above-average profit margins and are frequently ordered together?",
        expected_sql=(
            "WITH margins AS ("
            "SELECT p.product_id, p.product_name, "
            "(p.unit_price - p.cost_price) / NULLIF(p.unit_price, 0) AS margin "
            "FROM products p"
            "), avg_margin AS ("
            "SELECT AVG(margin) AS avg_margin FROM margins"
            "), frequent_pairs AS ("
            "SELECT od1.product_id AS product_a, od2.product_id AS product_b, "
            "COUNT(*) AS pair_count "
            "FROM order_details od1 "
            "JOIN order_details od2 ON od1.order_id = od2.order_id AND od1.product_id < od2.product_id "
            "GROUP BY od1.product_id, od2.product_id "
            "HAVING COUNT(*) >= 2"
            ") "
            "SELECT fp.product_a, pa.product_name AS product_a_name, "
            "fp.product_b, pb.product_name AS product_b_name, fp.pair_count "
            "FROM frequent_pairs fp "
            "JOIN margins ma ON ma.product_id = fp.product_a "
            "JOIN margins mb ON mb.product_id = fp.product_b "
            "JOIN avg_margin am ON 1 = 1 "
            "JOIN products pa ON pa.product_id = fp.product_a "
            "JOIN products pb ON pb.product_id = fp.product_b "
            "WHERE ma.margin > am.avg_margin AND mb.margin > am.avg_margin "
            "ORDER BY fp.pair_count DESC, fp.product_a, fp.product_b"
        ),
    ),
    AccuracyCase(
        category="complex",
        question="Show the year-over-year sales growth for each product category",
        expected_sql=(
            "WITH yearly_sales AS ("
            "SELECT c.category_name, SUBSTR(o.order_date, 1, 4) AS sales_year, "
            "SUM(od.unit_price * od.quantity * (1 - od.discount)) AS sales_total "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "JOIN products p ON p.product_id = od.product_id "
            "JOIN categories c ON c.category_id = p.category_id "
            "GROUP BY c.category_name, SUBSTR(o.order_date, 1, 4)"
            "), growth AS ("
            "SELECT ys.category_name, ys.sales_year, ys.sales_total, prev.sales_total AS prev_year_sales "
            "FROM yearly_sales ys "
            "LEFT JOIN yearly_sales prev "
            "ON prev.category_name = ys.category_name "
            "AND prev.sales_year = CAST(CAST(ys.sales_year AS INTEGER) - 1 AS TEXT)"
            ") "
            "SELECT category_name, sales_year, ROUND(sales_total, 2) AS sales_total, "
            "ROUND(CASE "
            "WHEN prev_year_sales IS NULL OR prev_year_sales = 0 THEN NULL "
            "ELSE ((sales_total - prev_year_sales) / prev_year_sales) * 100 "
            "END, 2) AS yoy_growth_pct "
            "FROM growth "
            "ORDER BY category_name, sales_year"
        ),
    ),
    AccuracyCase(
        category="complex",
        question="Identify customers who have placed orders for products from all categories",
        expected_sql=(
            "SELECT o.customer_id "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "JOIN products p ON p.product_id = od.product_id "
            "GROUP BY o.customer_id "
            "HAVING COUNT(DISTINCT p.category_id) = (SELECT COUNT(*) FROM categories) "
            "ORDER BY o.customer_id"
        ),
    ),
    AccuracyCase(
        category="complex",
        question="Find the most profitable month for each employee based on their order commissions",
        expected_sql=(
            "WITH employee_monthly AS ("
            "SELECT o.employee_id, SUBSTR(o.order_date, 1, 7) AS sales_month, "
            "SUM(od.unit_price * od.quantity * (1 - od.discount) * e.commission_rate) AS commission_value "
            "FROM orders o "
            "JOIN order_details od ON od.order_id = o.order_id "
            "JOIN employees e ON e.employee_id = o.employee_id "
            "GROUP BY o.employee_id, sales_month"
            "), ranked AS ("
            "SELECT employee_id, sales_month, commission_value, "
            "ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY commission_value DESC) AS rn "
            "FROM employee_monthly"
            ") "
            "SELECT employee_id, sales_month, ROUND(commission_value, 2) AS commission_value "
            "FROM ranked "
            "WHERE rn = 1 "
            "ORDER BY employee_id"
        ),
    ),
]


RULE_BASED_SQL_MAP: dict[str, str] = {case.question: case.expected_sql for case in ACCURACY_CASES}
