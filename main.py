import streamlit as st
from langchain_helper import get_few_shot_db_chain

# 1. Page Configuration
# Sets the browser tab title and icon
st.set_page_config(page_title="AtliQ T-Shirts: Database Q&A", page_icon="👕")

# 2. UI Header
st.title("AtliQ T-Shirts: Database Q&A 👕")

# 3. User Input
# Creates a text box for the user to type their question
question = st.text_input("Ask a question about your inventory:", placeholder="e.g., How many Nike white t-shirts are left?")

# 4. Logic Execution
if question:
    # Shows a loading animation while the LLM works
    with st.spinner("Analyzing database and generating answer..."):
        try:
            # Call the helper function to initialize the LangChain + Gemini + SQLite chain
            chain = get_few_shot_db_chain()
            
            # .invoke() is the modern way to run LangChain chains.
            # It returns a dictionary containing the 'result' key.
            response = chain.invoke({"query": question})

            # 5. Display Result
            st.header("Answer")
            st.success(response["result"])
            
        except Exception as e:
            # Error handling in case of API issues or SQL syntax errors
            st.error(f"An error occurred: {e}")
            st.info("Tip: Make sure your Google API Key is valid and the database file exists.")

# 6. Sidebar Info (Optional)
st.sidebar.markdown("""
### About
This app uses **Gemini 1.5 Flash** and **LangChain** to query a **SQLite** database using natural language.
""")