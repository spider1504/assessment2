import sqlite3
import os
import pandas as pd

# --------------------------
# DATABASE HANDLER CLASS
# --------------------------
class JobDatabase:
    def __init__(self, db_name="jobs.db"):
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.BASE_DIR, db_name)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def create_table(self):
        self.cursor.execute("DROP TABLE IF EXISTS jobs")
        self.cursor.execute("""
            CREATE TABLE jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT,
                company_name TEXT,
                location TEXT,
                salary TEXT,
                job_url TEXT
            )
        """)
        self.conn.commit()
        print("Jobs table created successfully.")

    def insert_jobs(self, job_list):
        for job in job_list:
            self.cursor.execute("""
                INSERT INTO jobs (job_title, company_name, location, salary, job_url)
                VALUES (?, ?, ?, ?, ?)
            """, (job["Job Title"], job["Company"], job["Location"], job["Salary"], job["Job URL"]))
        self.conn.commit()
        print(f"Inserted {len(job_list)} jobs into the database.")

    def export_to_excel(self, query="SELECT * FROM jobs", filename="all_jobs.xlsx"):
        df = pd.read_sql_query(query, self.conn)
        output_path = os.path.join(self.BASE_DIR, filename)
        df.to_excel(output_path, index=False)
        print(f"Data exported to Excel: {output_path}")

    def close(self):
        self.conn.close()
