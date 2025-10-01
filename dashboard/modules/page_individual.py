"""
Individual Monitor Page - 개인별 30일 안전도 달력
블랙박스 방식 데이터 관리: 달력으로 빠른 확인
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import os
import calendar

# 독립적으로 colors import
try:
    from modules.colors import COLORS, REGIONS
except ImportError:
    COLORS = {
        'safe': '#28A745',
        'alert': '#FACC15',
        'danger': '#D94A45',
        'accent': '#FF6B1A',
        'bg_odd': '#FFFBEB',
        'bg_even': '#F3F4F6'
    }
    REGIONS = ['Seoul', 'Busan', 'Daegu', 'Incheon', 'Gwangju', 'Daejeon', 'Ulsan', 
               'Sejong', 'Gyeonggi', 'Gangwon', 'Chungbuk', 'Chungnam', 'Jeonbuk', 
               'Jeonnam', 'Gyeongbuk', 'Gyeongnam', 'Jeju']

def load_region_people(region):
    """특정 지역의 사람들 목록 로드"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        if not os.path.exists(os.path.join(project_root, 'data')):
            project_root = os.getcwd()
        
        people_path = os.path.join(project_root, 'data', 'people', f'{region}_people.csv')
        
        if os.path.exists(people_path):
            df = pd.read_csv(people_path)
            df.columns = df.columns.str.strip()
            return df
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def load_person_data(region, person_id):
    """특정 개인의 센서 데이터 로드"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        if not os.path.exists(os.path.join(project_root, 'data')):
            project_root = os.getcwd()
        
        sensor_path = os.path.join(project_root, 'data', 'sensors', f'{region}_2025-09.csv')
        
        if os.path.exists(sensor_path):
            df = pd.read_csv(sensor_path)
            df.columns = df.columns.str.strip()
            
            # 컬럼명 정규화: PersonID 또는 person_id 둘 다 처리
            if 'person_id' in df.columns:
                df = df.rename(columns={'person_id': 'PersonID'})
            
            return df[df['PersonID'] == person_id]
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def render_individual_page():
    """개인별 모니터링 페이지"""
    
    st.title("👤 Individual Monitor")
    st.markdown("### 30-Day Safety Calendar - Quick Daily Status Check")
    
    # 1단계: 지역 선택
    col1, col2 = st.columns(2)
    
    with col1:
        selected_region = st.selectbox(
            "1️⃣ Select Region",
            REGIONS,
            index=1  # Busan 기본
        )
    
    # 해당 지역 사람들 로드
    people_df = load_region_people(selected_region)
    
    if people_df.empty:
        st.warning(f"No data available for {selected_region}")
        st.info("Currently, only **Busan** has complete data")
        return
    
    # 2단계: 개인 선택
    people_options = [
        f"{row['Name']} (Age {2025 - row['BirthYear']}, ID: {row['PersonID']})"
        for _, row in people_df.iterrows()
    ]
    
    with col2:
        selected_person_str = st.selectbox(
            "2️⃣ Select Person",
            people_options
        )
    
    # 선택된 사람의 ID 추출
    selected_idx = people_options.index(selected_person_str)
    selected_person = people_df.iloc[selected_idx]
    person_id = selected_person['PersonID']
    
    st.markdown("---")
    
    # 기본 정보 카드
    st.markdown("### 📋 Basic Information")
    
    info_col1, info_col2, info_col3, info_col4 = st.columns(4)
    
    with info_col1:
        st.metric("Name", selected_person['Name'])
    with info_col2:
        st.metric("Age", f"{2025 - selected_person['BirthYear']} years")
    with info_col3:
        st.metric("Region", selected_region)
    with info_col4:
        st.metric("Phone", selected_person['Phone'])
    
    st.markdown("---")
    
    # 센서 데이터 로드
    sensor_df = load_person_data(selected_region, person_id)
    
    if sensor_df.empty:
        st.warning("No sensor data available for this person")
        return
    
    # 센서 데이터 컬럼명 정규화 (소문자로 통일)
    sensor_df.columns = sensor_df.columns.str.lower()
    
    # 일별 안전도 계산
    daily_status = {}
    for _, row in sensor_df.iterrows():
        date = row['date']
        
        # 컬럼명 유연하게 처리 (evening 또는 night)
        bedroom_time3 = row.get('bedroom_evening', row.get('bedroom_night', 0))
        bathroom_time3 = row.get('bathroom_evening', row.get('bathroom_night', 0))
        
        bedroom_sum = row['bedroom_morning'] + row['bedroom_afternoon'] + bedroom_time3
        bathroom_sum = row['bathroom_morning'] + row['bathroom_afternoon'] + bathroom_time3
        
        if bedroom_sum == 0 or bathroom_sum == 0:
            status = "Danger"
        elif bedroom_sum == 1 or bathroom_sum == 1:
            status = "Alert"
        else:
            status = "Safe"
        
        daily_status[date] = status
    
    # 통계 계산
    safe_days = sum(1 for s in daily_status.values() if s == "Safe")
    alert_days = sum(1 for s in daily_status.values() if s == "Alert")
    danger_days = sum(1 for s in daily_status.values() if s == "Danger")
    total_days = len(daily_status)
    
    # 달력 표시
    st.markdown("### 📅 September 2025 Safety Calendar")
    
    # 달력 헤더
    cal_header = st.columns(7)
    weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    for i, day in enumerate(weekdays):
        with cal_header[i]:
            st.markdown(f"**{day}**")
    
    # 9월 달력 데이터
    cal_data = calendar.monthcalendar(2025, 9)
    
    # 달력 그리기
    for week in cal_data:
        week_cols = st.columns(7)
        for i, day in enumerate(week):
            if day == 0:  # 빈 날짜
                with week_cols[i]:
                    st.markdown(" ")
            else:
                date_str = f"2025-09-{day:02d}"
                status = daily_status.get(date_str, "No Data")
                
                # 상태에 따른 이모지와 색상
                if status == "Safe":
                    emoji = "🟢"
                    color = COLORS['safe']
                elif status == "Alert":
                    emoji = "🟡"
                    color = COLORS['alert']
                elif status == "Danger":
                    emoji = "🔴"
                    color = COLORS['danger']
                else:
                    emoji = "⚪"
                    color = "#CCCCCC"
                
                with week_cols[i]:
                    st.markdown(
                        f"<div style='text-align: center; padding: 10px; background: {color}20; border-radius: 8px;'>"
                        f"<div style='font-size: 24px;'>{emoji}</div>"
                        f"<div style='font-size: 14px; font-weight: bold;'>{day}</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
    
    st.markdown("---")
    
    # 월간 요약
    st.markdown("### 📊 Monthly Summary")
    
    sum_col1, sum_col2, sum_col3 = st.columns(3)
    
    with sum_col1:
        st.markdown(f"""
        <div style='background: {COLORS['safe']}20; padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: {COLORS['safe']}; margin: 0;'>{safe_days}일</h2>
            <p style='margin: 5px 0 0 0;'>✅ Safe ({safe_days/total_days*100:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with sum_col2:
        st.markdown(f"""
        <div style='background: {COLORS['alert']}20; padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: {COLORS['alert']}; margin: 0;'>{alert_days}일</h2>
            <p style='margin: 5px 0 0 0;'>⚠️ Alert ({alert_days/total_days*100:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with sum_col3:
        st.markdown(f"""
        <div style='background: {COLORS['danger']}20; padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: {COLORS['danger']}; margin: 0;'>{danger_days}일</h2>
            <p style='margin: 5px 0 0 0;'>🚨 Danger ({danger_days/total_days*100:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 위험 날짜 목록
    if danger_days > 0 or alert_days > 0:
        st.markdown("---")
        st.markdown("### ⚠️ Attention Required")
        
        if danger_days > 0:
            danger_dates = [date for date, status in daily_status.items() if status == "Danger"]
            st.error(f"🚨 **Danger Days**: {', '.join([d.split('-')[2] for d in danger_dates])}")
        
        if alert_days > 0:
            alert_dates = [date for date, status in daily_status.items() if status == "Alert"]
            st.warning(f"⚠️ **Alert Days**: {', '.join([d.split('-')[2] for d in alert_dates])}")
    
    # 하단 정보
    st.markdown("---")
    st.info(f"""
    📌 **Data Period**: September 2025 (30 days)  
    🔄 **Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}  
    💾 **Data Management**: Safe records deleted after 30 days (rolling), Danger/Alert records permanently stored
    """)