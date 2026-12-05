SELECT e.emp_name ,e.emp_city
FROM Employee1 e
JOIN Department1 d ON e.emp_id =d.emp_id where
d.dept_name = 'IT'