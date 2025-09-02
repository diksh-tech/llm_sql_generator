from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
import os
from dotenv import load_dotenv
import sqlite3
import re

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    user_query: str
    model_choice: str  # "llama" or "qwen"

def extract_select_query(text):
    match = re.search(r"(SELECT\s.+)", text, re.IGNORECASE | re.DOTALL)
    return match.group(1).strip() if match else None

def get_schema():
    db_path = r"C:\Users\sriva\OneDrive\Desktop\db_chatbot_anime\backend\Northwind.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    schema = ""
    for table in tables:
        table_name = table[0]
        if table_name.startswith("sqlite_"):
            continue
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        schema += f"{table_name}({', '.join(column_names)})\n"

    conn.close()
    return schema.strip()

def generate_sql(nl_query, model_choice):
    try:
        schema = get_schema()
        prompt = f"""
You are a SQL expert. Convert the following natural language query into a valid SQL SELECT statement for a SQLite database with this schema:

{schema}

User query: {nl_query}

Only return the SQL query. Do not include explanations or formatting. The query must be valid SQLite syntax.
        """

        model_name = "llama-3.3-70b-versatile" if model_choice == "llama" else "qwen/qwen3-32b"

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You write correct SELECT SQL queries for SQLite."},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            max_tokens=300
        )

        return response.choices[0].message.content.strip()
    except Exception as e:
        raise Exception(f"Error generating SQL: {str(e)}")

def execute_sql_query(sql_query):
    try:
        db_path = r"C:\Users\sriva\OneDrive\Desktop\db_chatbot_anime\backend\Northwind.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("Generated SQL:", sql_query)

        if not sql_query.strip().upper().startswith("SELECT"):
            conn.close()
            return {"status": "error", "message": "Only SELECT queries are allowed.", "sql": sql_query}

        cursor.execute(sql_query)
        results = cursor.fetchall()
        conn.close()
        return {"status": "success", "results": results, "sql": sql_query}
    except sqlite3.Error as e:
        print("SQLite Error:", str(e))
        return {"status": "error", "message": str(e), "sql": sql_query}

@app.post("/generate-sql/")
def get_sql(data: QueryRequest):
    try:
        raw_response = generate_sql(data.user_query, data.model_choice)
        sql_query = extract_select_query(raw_response)

        if not sql_query:
            return {
                "status": "error",
                "message": "Failed to extract a valid SELECT query.",
                "sql": raw_response
            }

        result = execute_sql_query(sql_query)
        return result
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "sql": None
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

