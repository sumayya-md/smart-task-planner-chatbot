# frontend/streamlit_app.py
import streamlit as st
import requests
import json

st.set_page_config(page_title="Smart Task Planner", layout='centered')
st.title("🧠 Smart Task Planner")
st.write("Enter a project goal and optional deadline (in days). The app will generate an actionable plan using an LLM.")

with st.form(key='goal_form'):
    goal = st.text_input("Goal", value="Develop and Deploy an AI Chatbot in 7 Days")
    deadline = st.number_input("Deadline (days, optional)", min_value=1, max_value=180, value=7)
    submit = st.form_submit_button("Generate Plan")

if submit:
    if not goal.strip():
        st.error("Please enter a goal")
    else:
        try:
            with st.spinner('Generating plan...'):
                resp = requests.post("http://127.0.0.1:8000/generate_plan", json={"goal": goal, "deadline_days": int(deadline)})
                resp.raise_for_status()
                data = resp.json()

            plan = data.get('plan', {})
            st.subheader("Generated Plan")
            st.json(plan)

            # Show table view
            if 'tasks' in plan:
                rows = []
                for t in plan['tasks']:
                    rows.append({
                        'ID': t.get('id'),
                        'Title': t.get('title'),
                        'Start': t.get('start_day'),
                        'End': t.get('end_day'),
                        'Est Days': t.get('estimated_days'),
                        'Depends On': ",".join(t.get('depends_on', []))
                    })
                st.table(rows)

        except Exception as e:
            st.error(f"Failed to generate plan: {e}")