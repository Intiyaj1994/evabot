-- Synthetic data. Run after docs/schema.sql and the Alembic migrations.
INSERT INTO locations (location_id, city, country_code, country_name) VALUES
  ('L01', 'Bengaluru', 'IN', 'India'),
  ('L02', 'Dubai',     'AE', 'United Arab Emirates'),
  ('L03', 'London',    'GB', 'United Kingdom'),
  ('L04', 'Singapore', 'SG', 'Singapore')
ON CONFLICT (location_id) DO NOTHING;

INSERT INTO grades (grade_id, grade_name, grade_level) VALUES
  ('G1', 'Associate',        1),
  ('G2', 'Senior Associate', 2),
  ('G3', 'Manager',          3),
  ('G4', 'Director',         4)
ON CONFLICT (grade_id) DO NOTHING;

INSERT INTO employees
  (employee_id, name, email, department, job_title, salary, gender, grade_id, location_id, manager_employee_id)
VALUES
  ('E005', 'Fatima Khan', 'fatima.khan@example.com', 'Operations', 'Operations Head', 130000, 'F', 'G4', 'L02', NULL),
  ('E004', 'John Mathew', 'john.mathew@example.com', 'IT',         'IT Manager',      120000, 'M', 'G3', 'L01', 'E005'),
  ('E003', 'Meera Shah',  'meera.shah@example.com',  'Finance',    'Finance Manager', 110000, 'F', 'G3', 'L04', 'E005'),
  ('E006', 'Emma Clark',  'emma.clark@example.com',  'HR',         'HR Manager',      105000, 'F', 'G3', 'L03', 'E005'),
  ('E007', 'Wei Tan',     'wei.tan@example.com',     'IT',         'Developer',        70000, 'M', 'G1', 'L04', 'E004'),
  ('E008', 'Omar Saleh',  'omar.saleh@example.com',  'Finance',    'Accountant',       65000, 'M', 'G1', 'L02', 'E003')
ON CONFLICT (employee_id) DO NOTHING;

UPDATE employees SET gender = 'F', grade_id = 'G2', location_id = 'L01', manager_employee_id = 'E003'
WHERE employee_id = 'E001';

UPDATE employees SET gender = 'M', grade_id = 'G2', location_id = 'L01', manager_employee_id = 'E004'
WHERE employee_id = 'E002';
