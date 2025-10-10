import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Smart Task Planner", layout="wide")

st.title("🧠 Smart Task Planner")

st.write("Enter a project goal and optional deadline (in days). The app will generate an actionable plan using AI reasoning.")

# Input fields
goal = st.text_input("Goal")
deadline_days = st.number_input("Deadline (days, optional)", min_value=1, step=1, value=7)

if st.button("Generate Plan"):
    if not goal.strip():
        st.error("Please enter a goal.")
    else:
        with st.spinner("Generating plan..."):
            try:
                # Call backend API
                response = requests.post(
                    "http://127.0.0.1:8000/generate_plan",
                    json={"goal": goal, "deadline_days": deadline_days}
                ).json()

                tasks = response["plan"]["tasks"]

                if not tasks:
                    st.warning("No tasks returned.")
                else:
                    # Convert tasks to DataFrame
                    df = pd.DataFrame(tasks)

                    # Format Depends On column
                    df["depends_on"] = df["depends_on"].apply(lambda x: ", ".join(x) if x else "-")

                    # Select columns to display
                    df_display = df[["id", "title", "start_day", "end_day", "estimated_days", "depends_on"]]
                    df_display.columns = ["ID", "Title", "Start", "End", "Est Days", "Depends On"]

                    st.subheader("Generated Plan")
                    st.dataframe(df_display)

                    # Optional: show full JSON
                    st.subheader("Raw JSON Output")
                    st.json(response["plan"])

            except Exception as e:
                st.error(f"Error: {e}")
