
api_key = "AIzaSyDxPKTbN4WpVrvjfxRvnCupSYIaY_ZTlQg"

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI,GoogleGenerativeAIEmbeddings
from langchain_community.utilities import SQLDatabase
from langchain_experimental.sql import SQLDatabaseChain
from langchain_community.vectorstores import FAISS
from langchain_core.example_selectors import SemanticSimilarityExampleSelector
from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate

from few_shot import few_shots

load_dotenv()

def get_few_shot_db_chain():
    # 1. Initialize Gemini 1.5 Flash (LLM)
    llm = ChatGoogleGenerativeAI(
    model="models/gemini-2.5-flash", 
    google_api_key=api_key,
    temperature=0.1
    )

    # 2. Connect to SQLite
    db = SQLDatabase.from_uri("sqlite:///database/schema.db", sample_rows_in_table_info=3)

    # 3. Setup HuggingFace Embeddings
    # This runs locally on your machine
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=api_key
    )
    
    # Create strings for vectorization
    to_vectorize = [" ".join([str(v) for v in example.values()]) for example in few_shots]
    
    # 4. Setup Vector Store (FAISS)
    vectorstore = FAISS.from_texts(to_vectorize, embeddings, metadatas=few_shots)
    
    example_selector = SemanticSimilarityExampleSelector(
        vectorstore=vectorstore,
        k=2,
    )

    # 5. SQLite Prompt Construction
    sqlite_prompt = """You are a SQLite expert. Given an input question, first create a syntactically correct SQLite query to run, then look at the results of the query and return the answer to the input question.
    Unless the user specifies in the question a specific number of examples to obtain, query for at most {top_k} results using the LIMIT clause as per SQLite.
    Never query for all columns from a table. You must query only the columns that are needed to answer the question. 
    Pay attention to use only the column names you can see in the tables below. Be careful to not query for columns that do not exist.
    If the question involves "today", use the DATE('now') function.
    
    Use the following format:
    
    Question: Question here
    SQLQuery: Query to run with no pre-amble
    SQLResult: Result of the SQLQuery
    Answer: Final answer here
    """

    example_prompt = PromptTemplate(
        input_variables=["Question", "SQLQuery", "SQLResult", "Answer"],
        template="\nQuestion: {Question}\nSQLQuery: {SQLQuery}\nSQLResult: {SQLResult}\nAnswer: {Answer}",
    )

    few_shot_prompt = FewShotPromptTemplate(
        example_selector=example_selector,
        example_prompt=example_prompt,
        prefix=sqlite_prompt,
        suffix="Question: {input}\nSQLQuery: ",
        input_variables=["input", "table_info", "top_k"], 
    )

    # 6. Initialize the SQL Chain
    chain = SQLDatabaseChain.from_llm(llm, db, verbose=True, prompt=few_shot_prompt)
    
    return chain