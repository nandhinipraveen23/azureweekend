import mysql.connector
import pandas as pd

from config import (
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_DATABASE
)


# Create MySQL connection
def get_connection():

    connection = mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE
    )

    return connection


# Fetch all employees
def get_all_employees():

    connection = get_connection()

    try:
        query = """
            SELECT id, name, email, department,
                   salary, city, joining_date
            FROM employees
            ORDER BY id
        """

        df = pd.read_sql(query, connection)

        return df

    finally:
        connection.close()


# Search employee by name
def search_employee(search_text):

    connection = get_connection()

    try:
        query = """
            SELECT id, name, email, department,
                   salary, city, joining_date
            FROM employees
            WHERE name LIKE %s OR email LIKE %s
        """

        search_value = f"%{search_text}%"

        df = pd.read_sql(
            query,
            connection,
            params=(search_value, search_value)
        )

        return df

    finally:
        connection.close()


# Filter employees by department
def get_employees_by_department(department):

    connection = get_connection()

    try:
        query = """
            SELECT id, name, email, department,
                   salary, city, joining_date
            FROM employees
            WHERE department = %s
            ORDER BY name
        """

        df = pd.read_sql(
            query,
            connection,
            params=(department,)
        )

        return df

    finally:
        connection.close()


# Get department-wise salary
def get_department_salary():

    connection = get_connection()

    try:
        query = """
            SELECT department,
                   COUNT(*) AS employee_count,
                   ROUND(AVG(salary), 2) AS average_salary,
                   MAX(salary) AS highest_salary
            FROM employees
            GROUP BY department
            ORDER BY department
        """

        df = pd.read_sql(query, connection)

        return df

    finally:
        connection.close()




# Find highest-paid employee
def get_highest_paid_employee():

    connection = get_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT id, name, department, salary, city
            FROM employees
            ORDER BY salary DESC
            LIMIT 1
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        connection.close()


# Get total employee count
def get_employee_count():

    connection = get_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT COUNT(*) AS total_employees
            FROM employees
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        connection.close()


# Get employees by city
def get_employees_by_city(city):

    connection = get_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT id, name, department, salary, city
            FROM employees
            WHERE city = %s
        """

        cursor.execute(query, (city,))

        return cursor.fetchall()

    finally:
        connection.close()


# Get average salary
def get_overall_average_salary():

    connection = get_connection()

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT ROUND(AVG(salary), 2) AS average_salary
            FROM employees
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:
        connection.close()
