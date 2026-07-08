import streamlit as st

from config.logging import configure_logging
from database.connection import create_mysql_engine
from graph.graph import build_graph
from tools.database_tool import DatabaseTool

configure_logging()

st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="AI",
    layout="wide",
)


@st.cache_resource(ttl=7200)
def configure_engine(
    mysql_host: str,
    mysql_user: str,
    mysql_password: str,
    mysql_database: str,
):
    return create_mysql_engine(
        host=mysql_host,
        user=mysql_user,
        password=mysql_password,
        database=mysql_database,
    )


@st.cache_resource(ttl=7200)
def configure_graph(
    mysql_host: str,
    mysql_user: str,
    mysql_password: str,
    mysql_database: str,
):
    engine = configure_engine(
        mysql_host=mysql_host,
        mysql_user=mysql_user,
        mysql_password=mysql_password,
        mysql_database=mysql_database,
    )
    return build_graph(engine), engine


def clear_resource_cache() -> None:
    configure_graph.clear()
    configure_engine.clear()


@st.dialog("Add Data")
def add_data_dialog(engine) -> None:
    database_tool = DatabaseTool(engine)
    upload_type = st.radio(
        "Import Type",
        ["Create New Table", "Append Existing Table"],
    )
    uploaded_file = st.file_uploader(
        "Upload Excel / CSV",
        type=["csv", "xlsx", "xls"],
    )

    if uploaded_file is None:
        return

    try:
        dataframe = database_tool.load_file(uploaded_file)
    except Exception as exc:
        st.error(str(exc))
        return

    st.subheader("Preview")
    st.dataframe(dataframe, use_container_width=True)
    st.caption(f"Rows: {len(dataframe)} | Columns: {len(dataframe.columns)}")

    if upload_type == "Create New Table":
        default_name = uploaded_file.name.rsplit(".", 1)[0]
        table_name = st.text_input("Table Name", value=default_name)
        if st.button("Create Table", use_container_width=True):
            try:
                created_table = database_tool.create_table(dataframe, table_name)
                clear_resource_cache()
                st.success(f"Table `{created_table}` created successfully.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        return

    tables = database_tool.list_tables()
    if not tables:
        st.info("No tables found.")
        return

    selected_table = st.selectbox("Select Table", tables)
    if st.button("Append Data", use_container_width=True):
        try:
            appended_table = database_tool.append_table(dataframe, selected_table)
            clear_resource_cache()
            st.success(f"Data appended to `{appended_table}` successfully.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def render_assistant_message(message: dict) -> None:
    with st.chat_message("assistant"):
        st.write(message.get("answer", ""))
        if message.get("dataframe") is not None:
            with st.expander("Data", expanded=False):
                st.dataframe(message["dataframe"], use_container_width=True)
        if message.get("chart") is not None:
            st.plotly_chart(message["chart"], use_container_width=True)
        if message.get("analysis"):
            with st.expander("Insights", expanded=True):
                st.write(message["analysis"])
        if message.get("sql_query"):
            with st.expander("SQL", expanded=False):
                st.code(message["sql_query"], language="sql")


st.title("AI Data Analyst")
mysql_host = "localhost"
mysql_host = "localhost"
mysql_user="root"
    
with st.sidebar:
    st.header("MySQL Database")
    
    mysql_password = st.text_input("MySQL Password", type="password")
    mysql_database = st.text_input("MySQL Database")

    clear_history = st.button("Clear message history", use_container_width=True)

if clear_history or "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "answer": "How can I help you?"}
    ]

graph = None
engine = None

try:
    graph, engine = configure_graph(
        mysql_host=mysql_host,
        mysql_user=mysql_user,
        mysql_password=mysql_password,
        mysql_database=mysql_database,
    )
except Exception as exc:
    st.warning(str(exc))

top_left, top_right = st.columns([8, 1])
with top_right:
    if st.button("Add Data", use_container_width=True):
        if engine is None:
            st.warning("Please connect to MySQL first.")
        else:
            add_data_dialog(engine)

st.divider()

for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user"):
            st.write(message["content"])
    else:
        render_assistant_message(message)

user_query = st.chat_input("Ask anything from the database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.write(user_query)

    if graph is None:
        assistant_message = {
            "role": "assistant",
            "answer": "Please provide valid MySQL connection details and GROQ_API_KEY.",
        }
        render_assistant_message(assistant_message)
        st.session_state.messages.append(assistant_message)
    else:
        with st.spinner("Analyzing..."):
            try:
                result = graph.invoke(
                    {
                        "user_query": user_query,
                        "metadata": {},
                    }
                )
                assistant_message = {
                    "role": "assistant",
                    "answer": result.get("answer", ""),
                    "sql_query": result.get("sql_query"),
                    "dataframe": result.get("dataframe"),
                    "chart": result.get("chart"),
                    "analysis": result.get("analysis"),
                    "metadata": result.get("metadata"),
                }
            except Exception as exc:
                assistant_message = {
                    "role": "assistant",
                    "answer": f"Error: {exc}",
                }

        render_assistant_message(assistant_message)
        st.session_state.messages.append(assistant_message)
