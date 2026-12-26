import streamlit as st
import pandas as pd
from datetime import date

st.title("용돈 관리 앱")
st.write("나의 수입과 지출을 관리해 보세요.")

# 기록을 저장할 리스트 생성
if "records" not in st.session_state:
    st.session_state.records = []

# 화면을 3개의 탭으로 나누기
tab1, tab2, tab3 = st.tabs(["입력", "기록", "분석"])

# 입력 탭
with tab1:
    st.subheader("용돈 기록 입력")

    with st.form("money_form"):
        input_date = st.date_input("날짜", value=date.today())
        category = st.selectbox("구분", ["수입", "지출"])
        item = st.text_input("항목", placeholder="예: 용돈, 간식")
        classification = st.selectbox(
            "분류", ["용돈", "간식", "교통", "문구", "취미", "기타"]
        )
        amount = st.number_input("금액", min_value=0, step=1000)
        submit = st.form_submit_button("기록 추가")

        # 입력 내용을 리스트에 저장
        if submit:
            if item.strip() and amount > 0:
                st.session_state.records.append({
                    "날짜": input_date,
                    "구분": category,
                    "항목": item,
                    "분류": classification,
                    "금액": amount
                })
                st.success("기록이 추가되었습니다.")
            else:
                st.warning("항목과 금액을 올바르게 입력하세요.")

# 데이터프레임 생성
df = pd.DataFrame(st.session_state.records)

# 수입과 지출 합계 계산
if not df.empty:
    total_income = df[df["구분"] == "수입"]["금액"].sum()
    total_expense = df[df["구분"] == "지출"]["금액"].sum()
else:
    total_income = 0
    total_expense = 0

balance = total_income - total_expense

# 기록 탭
with tab2:
    st.subheader("용돈 현황")

    col1, col2, col3 = st.columns(3)
    col1.metric("총수입", f"{total_income:,}원")
    col2.metric("총지출", f"{total_expense:,}원")
    col3.metric("남은 돈", f"{balance:,}원")

    st.subheader("전체 기록")

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        # 전체 기록을 CSV 파일로 다운로드
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="CSV 다운로드",
            data=csv,
            file_name="용돈기록.csv",
            mime="text/csv"
        )
    else:
        st.info("아직 등록된 기록이 없습니다.")

# 분석 탭
with tab3:
    st.subheader("분류별 지출 분석")

    if not df.empty:
        # 지출 기록만 선택
        expense_df = df[df["구분"] == "지출"]

        # 분류별 지출 금액 합계 계산
        category_sum = expense_df.groupby("분류")["금액"].sum()

        if not category_sum.empty:
            st.bar_chart(category_sum)
        else:
            st.info("아직 지출 기록이 없습니다.")
    else:
        st.info("분석할 기록이 없습니다.")
