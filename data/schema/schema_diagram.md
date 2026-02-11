# Schema Diagram

```mermaid
erDiagram
    customers ||--o{ orders : places
    employees ||--o{ orders : processes
    shippers ||--o{ orders : ships
    orders ||--o{ order_details : contains
    products ||--o{ order_details : line_item
    suppliers ||--o{ products : supplies
    categories ||--o{ products : categorizes
    regions ||--o{ territories : contains
    employees ||--o{ employee_territories : assigned
    territories ||--o{ employee_territories : covers
    customer_demographics ||--o{ customer_customer_demo : maps
    customers ||--o{ customer_customer_demo : classified
```
