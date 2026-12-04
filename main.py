import os
import input_type
import plot_data
import kagglehub
import pandas as pd
import streamlit as st


def reset_dataset_state():
    for key in ("df", "active_graph", "operation_select"):
        st.session_state.pop(key, None)


st.title("App to take input of any dataset and display it")

# Step 2 is cleared as soon as the user chooses a different dataset type.
dropdown = st.selectbox(
    "Select the type of dataset",
    ["Kaggle Dataset", "CSV Dataset", "Excel Dataset"],
    key="dataset_source",
    on_change=reset_dataset_state,
)

if "df" in st.session_state and st.button("Start over with a new dataset"):
        reset_dataset_state()
        st.rerun()

with st.form("Import Dataset"):
    st.write("Enter the type of dataset you want to fill:")
    #dropdown = st.selectbox("Select the type of dataset", ["Kaggle Dataset", "CSV Dataset", "Excel Dataset"])
    if dropdown == "Kaggle Dataset":
        kaggle_link = st.text_input("Enter the kaggle link")
        if not kaggle_link.strip():
            st.write("Please enter a Kaggle link.")
        else:
            is_valid, dataset_name, download_name = input_type.check_kaggle_link(kaggle_link)
            if is_valid:
                st.write(f"You have entered the kaggle link: {kaggle_link}")
                st.write(f"Dataset name: {dataset_name}")
            else:
                st.write("Invalid kaggle link entered.")
    elif dropdown == "CSV Dataset":
        csv_file = st.file_uploader("Upload a CSV file", type=["csv"])
        if csv_file is None:
            st.write("Please upload a CSV file.")
    elif dropdown == "Excel Dataset":
        excel_file = st.file_uploader("Upload an Excel file", type=["xlsx", "xls"])
        if excel_file is None:
            st.write("Please upload an Excel file.")
    submitted = st.form_submit_button("Submit")


if submitted:
    if dropdown == "Kaggle Dataset" and kaggle_link.strip() and is_valid:
        download_data = kagglehub.dataset_download(download_name)
        csv_files = []
        for root, dirs, files in os.walk(download_data):
            for file in files:
                if file.endswith((".csv", ".xlsx")):
                    csv_files.append(os.path.join(root, file))
        st.success(f"Dataset {dataset_name} downloaded successfully!")
        df = pd.read_csv(csv_files[0]) if csv_files[0].endswith(".csv") else pd.read_excel(csv_files[0])
        st.dataframe(df)
    elif dropdown == "CSV Dataset" and csv_file is not None:
        df = pd.read_csv(csv_file)
        st.write("CSV file uploaded successfully!")
        st.dataframe(df)
    elif dropdown == "Excel Dataset" and excel_file is not None:
        df = pd.read_excel(excel_file)
        st.write("Excel file uploaded successfully!")
        st.dataframe(df)
    else:
        df = None
    if df is not None:
        st.session_state['df'] = df
        st.session_state.pop("active_graph", None)


if 'df' in st.session_state:
    df = st.session_state['df']
    choice = st.selectbox("Select Operation", ["Plot Data", "Calculate Statistics", "Data Management"],key="operation_select")
    if choice == "Plot Data":
        plot_data.run(df)
    elif choice == "Calculate Statistics":
        st.subheader("Calculate Statistics")
        st.write("This feature is under development.")
    elif choice == "Data Management":
        st.subheader("Data Management")
        st.write("This feature is under development.")
