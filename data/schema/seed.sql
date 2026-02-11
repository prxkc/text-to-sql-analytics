DELETE FROM order_details;
DELETE FROM orders;
DELETE FROM products;
DELETE FROM categories;
DELETE FROM suppliers;
DELETE FROM shippers;
DELETE FROM customer_customer_demo;
DELETE FROM customer_demographics;
DELETE FROM customers;
DELETE FROM employee_territories;
DELETE FROM employees;
DELETE FROM territories;
DELETE FROM regions;
DELETE FROM us_states;

INSERT INTO regions (region_id, region_description) VALUES
  (1, 'North America'),
  (2, 'Europe');

INSERT INTO territories (territory_id, territory_description, region_id) VALUES
  ('01581', 'Westboro', 1),
  ('01730', 'Bedford', 1),
  ('10019', 'New York', 1),
  ('75001', 'Paris', 2);

INSERT INTO employees (employee_id, last_name, first_name, title, birth_date, hire_date, reports_to, city, country, commission_rate) VALUES
  (1, 'Davolio', 'Nancy', 'Sales Representative', '1968-12-08', '1994-05-01', NULL, 'Seattle', 'USA', 0.06),
  (2, 'Fuller', 'Andrew', 'Vice President Sales', '1952-02-19', '1992-08-14', NULL, 'Tacoma', 'USA', 0.10),
  (3, 'Leverling', 'Janet', 'Sales Representative', '1963-08-30', '1994-04-01', 2, 'Kirkland', 'USA', 0.05),
  (4, 'Peacock', 'Margaret', 'Sales Manager', '1937-09-19', '1993-05-03', 2, 'Redmond', 'USA', 0.08);

INSERT INTO employee_territories (employee_id, territory_id) VALUES
  (1, '01581'),
  (1, '01730'),
  (3, '10019'),
  (4, '75001');

INSERT INTO customer_demographics (customer_type_id, customer_desc) VALUES
  ('RETAIL', 'Retail customers'),
  ('WHOLESALE', 'Wholesale buyers');

INSERT INTO customers (customer_id, company_name, contact_name, city, country) VALUES
  ('ALFKI', 'Alfreds Futterkiste', 'Maria Anders', 'Berlin', 'Germany'),
  ('BLAUS', 'Blauer See Delikatessen', 'Hanna Moos', 'Mannheim', 'Germany'),
  ('BERGS', 'Berglunds snabbkop', 'Christina Berglund', 'Lulea', 'Sweden'),
  ('BONAP', 'Bon app''', 'Laurence Lebihan', 'Marseille', 'France'),
  ('FRANK', 'Frankenversand', 'Peter Franken', 'Munchen', 'Germany'),
  ('FOLKO', 'Folk och fa HB', 'Maria Larsson', 'Bracke', 'Sweden'),
  ('RATTC', 'Rattlesnake Canyon Grocery', 'Paula Wilson', 'Albuquerque', 'USA'),
  ('AROUT', 'Around the Horn', 'Thomas Hardy', 'London', 'UK');

INSERT INTO customer_customer_demo (customer_id, customer_type_id) VALUES
  ('ALFKI', 'WHOLESALE'),
  ('BLAUS', 'RETAIL'),
  ('BERGS', 'WHOLESALE'),
  ('BONAP', 'RETAIL');

INSERT INTO shippers (shipper_id, company_name, phone) VALUES
  (1, 'Speedy Express', '(503) 555-9831'),
  (2, 'United Package', '(503) 555-3199'),
  (3, 'Federal Shipping', '(503) 555-9931');

INSERT INTO suppliers (supplier_id, company_name, country) VALUES
  (1, 'Exotic Liquids', 'UK'),
  (2, 'New Orleans Cajun Delights', 'USA'),
  (3, 'Tokyo Traders', 'Japan');

INSERT INTO categories (category_id, category_name, description) VALUES
  (1, 'Beverages', 'Soft drinks, coffees, teas, beers, and ales'),
  (2, 'Condiments', 'Sweet and savory sauces, relishes, spreads, and seasonings'),
  (3, 'Produce', 'Dried fruit and bean curd'),
  (4, 'Seafood', 'Seaweed and fish');

INSERT INTO products (product_id, product_name, supplier_id, category_id, quantity_per_unit, unit_price, cost_price, units_in_stock, discontinued) VALUES
  (1, 'Chai', 1, 1, '10 boxes x 20 bags', 18.00, 10.00, 39, 0),
  (2, 'Chang', 1, 1, '24 - 12 oz bottles', 19.00, 11.00, 17, 0),
  (3, 'Aniseed Syrup', 1, 2, '12 - 550 ml bottles', 10.00, 6.00, 13, 0),
  (4, 'Chef Anton''s Cajun Seasoning', 2, 2, '48 - 6 oz jars', 22.00, 13.00, 0, 0),
  (5, 'Grandma''s Boysenberry Spread', 2, 2, '12 - 8 oz jars', 25.00, 14.00, 120, 0),
  (6, 'Uncle Bob''s Dried Pears', 3, 3, '12 - 1 lb pkgs.', 30.00, 20.00, 15, 0),
  (7, 'Ikura', 3, 4, '12 - 200 ml jars', 31.00, 17.00, 0, 1),
  (8, 'Konbu', 3, 4, '2 kg box', 6.00, 3.00, 24, 0),
  (9, 'Tofu', 2, 3, '40 - 100 g pkgs.', 23.25, 12.00, 35, 0),
  (10, 'Pavlova', 2, 1, '32 - 500 g boxes', 17.45, 9.00, 0, 0);

INSERT INTO orders (order_id, customer_id, employee_id, order_date, required_date, shipped_date, ship_via, freight, ship_name, ship_city, ship_country) VALUES
  (101, 'ALFKI', 1, '1997-01-15', '1997-02-15', '1997-01-20', 1, 32.38, 'Alfreds Futterkiste', 'Berlin', 'Germany'),
  (102, 'BLAUS', 3, '1997-02-03', '1997-03-03', '1997-02-10', 2, 11.61, 'Blauer See Delikatessen', 'Mannheim', 'Germany'),
  (103, 'BONAP', 1, '1997-02-18', '1997-03-18', '1997-02-24', 2, 65.83, 'Bon app''', 'Marseille', 'France'),
  (104, 'FRANK', 4, '1997-03-01', '1997-03-29', '1997-03-06', 3, 41.34, 'Frankenversand', 'Munchen', 'Germany'),
  (105, 'ALFKI', 2, '1997-04-10', '1997-05-08', '1997-04-16', 1, 51.30, 'Alfreds Futterkiste', 'Berlin', 'Germany'),
  (106, 'BERGS', 3, '1997-04-28', '1997-05-26', '1997-05-02', 1, 58.17, 'Berglunds snabbkop', 'Lulea', 'Sweden'),
  (107, 'RATTC', 1, '1997-05-14', '1997-06-11', '1997-05-20', 3, 22.98, 'Rattlesnake Canyon Grocery', 'Albuquerque', 'USA'),
  (108, 'FOLKO', 4, '1997-06-09', '1997-07-07', '1997-06-14', 2, 148.33, 'Folk och fa HB', 'Bracke', 'Sweden'),
  (109, 'ALFKI', 1, '1997-07-05', '1997-08-02', '1997-07-11', 1, 13.84, 'Alfreds Futterkiste', 'Berlin', 'Germany'),
  (110, 'AROUT', 2, '1997-08-22', '1997-09-19', '1997-08-28', 3, 44.12, 'Around the Horn', 'London', 'UK'),
  (111, 'BERGS', 3, '1997-09-12', '1997-10-10', '1997-09-18', 2, 7.45, 'Berglunds snabbkop', 'Lulea', 'Sweden'),
  (112, 'RATTC', 1, '1997-09-29', '1997-10-27', '1997-10-04', 1, 81.91, 'Rattlesnake Canyon Grocery', 'Albuquerque', 'USA'),
  (113, 'ALFKI', 2, '1997-10-20', '1997-11-17', '1997-10-26', 2, 24.55, 'Alfreds Futterkiste', 'Berlin', 'Germany'),
  (114, 'BONAP', 4, '1997-11-07', '1997-12-05', '1997-11-14', 3, 19.05, 'Bon app''', 'Marseille', 'France'),
  (115, 'FRANK', 1, '1997-12-15', '1998-01-12', '1997-12-22', 1, 33.97, 'Frankenversand', 'Munchen', 'Germany'),
  (116, 'BLAUS', 3, '1998-01-12', '1998-02-09', '1998-01-18', 2, 64.70, 'Blauer See Delikatessen', 'Mannheim', 'Germany'),
  (117, 'ALFKI', 1, '1998-03-03', '1998-03-31', '1998-03-08', 3, 12.14, 'Alfreds Futterkiste', 'Berlin', 'Germany'),
  (118, 'FOLKO', 4, '1998-05-19', '1998-06-16', '1998-05-24', 1, 27.66, 'Folk och fa HB', 'Bracke', 'Sweden');

INSERT INTO order_details (order_id, product_id, unit_price, quantity, discount) VALUES
  (101, 1, 18.00, 10, 0.00),
  (101, 4, 22.00, 5, 0.10),
  (102, 2, 19.00, 20, 0.05),
  (102, 3, 10.00, 15, 0.00),
  (103, 5, 25.00, 8, 0.00),
  (103, 1, 18.00, 12, 0.05),
  (104, 4, 22.00, 20, 0.00),
  (104, 10, 17.45, 10, 0.00),
  (105, 6, 30.00, 7, 0.00),
  (105, 1, 18.00, 6, 0.00),
  (106, 8, 6.00, 30, 0.00),
  (106, 2, 19.00, 12, 0.05),
  (107, 9, 23.25, 14, 0.00),
  (107, 3, 10.00, 16, 0.00),
  (108, 1, 18.00, 20, 0.00),
  (108, 6, 30.00, 5, 0.00),
  (109, 4, 22.00, 12, 0.10),
  (109, 5, 25.00, 10, 0.00),
  (110, 8, 6.00, 25, 0.00),
  (110, 7, 31.00, 4, 0.00),
  (111, 2, 19.00, 10, 0.00),
  (111, 10, 17.45, 6, 0.00),
  (112, 9, 23.25, 8, 0.00),
  (112, 5, 25.00, 7, 0.00),
  (113, 1, 18.00, 15, 0.05),
  (113, 3, 10.00, 12, 0.00),
  (114, 6, 30.00, 9, 0.00),
  (114, 8, 6.00, 18, 0.00),
  (115, 4, 22.00, 11, 0.00),
  (115, 2, 19.00, 13, 0.05),
  (116, 5, 25.00, 14, 0.00),
  (116, 1, 18.00, 9, 0.00),
  (117, 10, 17.45, 16, 0.00),
  (117, 3, 10.00, 10, 0.00),
  (118, 6, 30.00, 12, 0.00),
  (118, 9, 23.25, 6, 0.00);

INSERT INTO us_states (state_id, state_name, state_abbr) VALUES
  (1, 'Washington', 'WA'),
  (2, 'New York', 'NY'),
  (3, 'California', 'CA');
