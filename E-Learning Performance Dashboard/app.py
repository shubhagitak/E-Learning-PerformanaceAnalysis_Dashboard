import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="E-Learning Performance Dashboard", layout="wide")

st.title("🎓 E-Learning Performance Analysis Dashboard")
st.markdown("Gain insights into student performance and identify areas for improvement in an e-learning environment.")

uploaded_file = st.sidebar.file_uploader("📂 Upload your cleaned dataset (CSV)", type=["csv"])

@st.cache_data
def load_data(file):
    if file is not None:
        df = pd.read_csv(file)
    else:
        df = pd.read_csv("Cleaned_Elearning_Data.csv")  # Default fallback
    return df

try:
    df = load_data(uploaded_file)
except FileNotFoundError:
    st.error("⚠️ Dataset not found! Please upload your 'Cleaned_Elearning_Data.csv' file.")
    st.stop()

def assign_badge(score):
    if score >= 85:
        return "🥇 High Achiever"
    elif score >= 70:
        return "🥈 Performer"
    else:
        return "🥉 Needs Improvement"

df["Performance_Badge"] = df["Exam_Score"].apply(assign_badge)

st.sidebar.header("🎚️ Filter Options")
selected_gender = st.sidebar.selectbox("Select Gender", options=["All"] + sorted(df["Gender"].dropna().unique().tolist()))
selected_school = st.sidebar.selectbox("Select School Type", options=["All"] + sorted(df["School_Type"].dropna().unique().tolist()))

filtered_df = df.copy()
if selected_gender != "All":
    filtered_df = filtered_df[filtered_df["Gender"] == selected_gender]
if selected_school != "All":
    filtered_df = filtered_df[filtered_df["School_Type"] == selected_school]

st.subheader("📊 Key Performance Indicators")

avg_score = filtered_df["Exam_Score"].mean()
avg_attendance = filtered_df["Attendance"].mean()
avg_study = filtered_df["Hours_Studied"].mean()

def get_card_color(value, high, medium):
    if value >= high:
        return "#5aba5d"  
    elif value >= medium:
        return "#b1a732"  
    else:
        return "#c94a57"  

score_color = get_card_color(avg_score, 85, 70)
att_color = get_card_color(avg_attendance, 85, 75)
study_color = get_card_color(avg_study, 4, 2)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        f"""
        <div style="background-color:{score_color};padding:20px;border-radius:15px;text-align:center;">
            <h3>📘 Avg Exam Score</h3>
            <h2>{avg_score:.2f}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )
with col2:
    st.markdown(
        f"""
        <div style="background-color:{att_color};padding:20px;border-radius:15px;text-align:center;">
            <h3>📅 Avg Attendance (%)</h3>
            <h2>{avg_attendance:.1f}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )
with col3:
    st.markdown(
        f"""
        <div style="background-color:{study_color};padding:20px;border-radius:15px;text-align:center;">
            <h3>💪 Avg Study Hours</h3>
            <h2>{avg_study:.1f}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

with st.expander("📋 View Dataset"):
    st.dataframe(filtered_df.head())

colA, colB = st.columns(2)

with colA:
    st.subheader("👨‍👩‍👧 Avg Exam Score by Parental Involvement")
    par_score = filtered_df.groupby("Parental_Involvement")["Exam_Score"].mean().sort_values()
    figA, axA = plt.subplots(figsize=(5,4))
    sns.barplot(x=par_score.values, y=par_score.index, hue=par_score.index, legend=False, palette="viridis", ax=axA)
    axA.set_xlabel("Average Exam Score")
    axA.set_ylabel("")
    st.pyplot(figA)

with colB:
    st.subheader("🏫 Student Distribution by School Type")
    school_counts = filtered_df["School_Type"].value_counts()
    figB, axB = plt.subplots(figsize=(4,4))
    axB.pie(
        school_counts,
        labels=school_counts.index,
        autopct='%1.1f%%',
        startangle=90,
        colors=sns.color_palette("pastel"),
        wedgeprops={"edgecolor": "white"}
    )
    st.pyplot(figB)

colC, colD = st.columns(2)

with colC:
    st.subheader("🔥 Engagement Overview")
    engagement_data = {
        "High Motivation": (filtered_df["Motivation_Level"] == "High").sum(),
        "Good Attendance (>80%)": (filtered_df["Attendance"] > 80).sum(),
        "Regular Study (>3 hrs)": (filtered_df["Hours_Studied"] > 3).sum()
    }
    engagement_df = pd.DataFrame(list(engagement_data.items()), columns=["Factor", "Count"])
    figC, axC = plt.subplots(figsize=(5,4))
    sns.barplot(data=engagement_df, x="Count", y="Factor", hue="Factor", legend=False, palette="coolwarm", ax=axC)
    st.pyplot(figC)

with colD:
    st.subheader("📘 Exam Score Distribution")
    figD, axD = plt.subplots(figsize=(5,4))
    sns.histplot(filtered_df["Exam_Score"], kde=True, bins=20, color="skyblue", ax=axD)
    st.pyplot(figD)

colE, colF = st.columns(2)

with colE:
    st.subheader("📈 Study Hours vs Exam Score")
    trend_data = filtered_df.groupby("Hours_Studied")["Exam_Score"].mean().reset_index()
    figE, axE = plt.subplots(figsize=(5,4))
    sns.lineplot(data=trend_data, x="Hours_Studied", y="Exam_Score", marker="o", color="green", ax=axE)
    st.pyplot(figE)

with colF:
    st.subheader("🧠 Correlation Between Factors")
    numeric_df = filtered_df.select_dtypes("number")
    figF, axF = plt.subplots(figsize=(5,4))
    sns.heatmap(numeric_df.corr(), annot=True, cmap="Greens", ax=axF, cbar=False)
    st.pyplot(figF)

st.subheader("🏅 Student Achievement Badges")
badge_counts = filtered_df["Performance_Badge"].value_counts()
colG, colH = st.columns(2)
with colG:
    st.dataframe(filtered_df[["Exam_Score", "Performance_Badge"]].head(10))
with colH:
    figG, axG = plt.subplots(figsize=(4,4))
    sns.barplot(x=badge_counts.values, y=badge_counts.index, hue=badge_counts.index, legend=False, palette="pastel", ax=axG)
    axG.set_xlabel("Number of Students")
    axG.set_ylabel("")
    st.pyplot(figG)

st.markdown("""
### 💡 Insights:
- Students with **high parental involvement** and **consistent attendance** perform better.  
- **Engagement** (motivation, attendance, study hours) strongly influences results.  
- **Color-coded KPI cards** highlight key performance strengths and weaknesses.  
- Use **badges** to motivate learners and recognize achievement levels.  
""")

st.markdown("---")
