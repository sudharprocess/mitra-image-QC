import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

st.title("AI Image Validation Tool")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:

    if "data" not in st.session_state:

        df = pd.read_excel(uploaded_file)

        # Clean column names
        df.columns = df.columns.str.strip()

        # Detect ID column automatically
        if "id" in df.columns:
            id_col = "id"
        elif "ID" in df.columns:
            id_col = "ID"
        else:
            id_col = df.columns[0]

        st.session_state.id_col = id_col

        if "Manual_AI_Check" not in df.columns:
            df["Manual_AI_Check"] = ""

        if "Reviewer_Comments" not in df.columns:
            df["Reviewer_Comments"] = ""

        st.session_state.data = df
        st.session_state.index = 0

    df = st.session_state.data
    id_col = st.session_state.id_col

    # Sidebar controls
    st.sidebar.header("Controls")

    filter_option = st.sidebar.selectbox(
        "AI Status Filter",
        ["All","Yes","No"]
    )

    search_id = st.sidebar.text_input("Search by ID")

    if filter_option == "Yes":
        view_df = df[df["Image_ai_status"].astype(str).str.lower()=="yes"]
    elif filter_option == "No":
        view_df = df[df["Image_ai_status"].astype(str).str.lower()=="no"]
    else:
        view_df = df

    if search_id:
        view_df = view_df[view_df[id_col].astype(str)==search_id]

    total = len(view_df)

    reviewed = df["Manual_AI_Check"].isin(["Yes","No"]).sum()

    st.progress(reviewed/len(df))
    st.write(f"Progress: {reviewed} / {len(df)} reviewed")

    start = st.session_state.index
    end = min(start+9,total)

    rows = view_df.iloc[start:end]

    cols = st.columns(3)

    for i,(idx,row) in enumerate(rows.iterrows()):

        col = cols[i%3]

        with col:

            st.markdown(f"### ID: {row[id_col]}")

            st.image(row["Image"],use_container_width=True)

            ai_status = str(row["Image_ai_status"]).lower()

            if ai_status == "yes":
                st.success(f"AI Status: {row['Image_ai_status']}")
            else:
                st.error(f"AI Status: {row['Image_ai_status']}")

            st.write("Activity:",row.get("Activity Description",""))
            st.write("Activity Description Mitra:",row.get("Activity Description Mitra",""))

            manual = st.radio(
                "Manual Check",
                ["","Yes","No"],
                index=0 if row["Manual_AI_Check"]=="" else 1 if row["Manual_AI_Check"]=="Yes" else 2,
                key="check_"+str(row[id_col])
            )

            if manual in ["Yes","No"]:
                df.loc[df[id_col]==row[id_col],"Manual_AI_Check"]=manual

            comment = st.text_area(
                "Comments",
                value=row["Reviewer_Comments"],
                key="comment_"+str(row[id_col])
            )

            df.loc[df[id_col]==row[id_col],"Reviewer_Comments"]=comment

            if manual != "" and manual.lower()!=ai_status:
                st.warning("⚠ AI Prediction Mismatch")

    st.markdown("---")

    col1,col2,col3 = st.columns(3)

    with col1:
        if st.button("Previous"):
            if st.session_state.index >=9:
                st.session_state.index -=9
                st.rerun()

    with col2:
        if st.button("Next"):
            if st.session_state.index+9 < total:
                st.session_state.index +=9
                st.rerun()

    with col3:
        if st.button("Export Excel"):

            output="AI_validation_output.xlsx"

            df.to_excel(output,index=False)

            with open(output,"rb") as f:
                st.download_button(
                    "Download Output",
                    f,
                    file_name="AI_validation_output.xlsx"
                )