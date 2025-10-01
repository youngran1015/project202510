"""
Regional Details Page - 완전 독립적 설계
analyzer 의존성 없이 자체적으로 데이터 로드
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import os

# 독립적으로 colors import
try:
    from modules.colors import COLORS, REGIONS
except ImportError:
    # colors 모듈이 없어도 기본값으로 작동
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

def load_data_independent(region, year_month="2025-09"):
    """
    독립적으로 데이터 로드 (analyzer 없이)
    
    Args:
        region: 지역명 (예: "Busan")
        year_month: 연월 (예: "2025-09")
    
    Returns:
        people_df, sensors_df
    """
    try:
        # 프로젝트 루트 경로 찾기 (여러 방법 시도)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 방법 1: modules 폴더에서 3단계 위로
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        # 방법 2: data 폴더가 있는 곳 찾기
        if not os.path.exists(os.path.join(project_root, 'data')):
            # 현재 작업 디렉토리에서 찾기
            project_root = os.getcwd()
        
        # 데이터 경로
        people_path = os.path.join(project_root, 'data', 'people', f'{region}_people.csv')
        sensor_path = os.path.join(project_root, 'data', 'sensors', f'{region}_{year_month}.csv')
        
        # 디버깅: 경로 출력 (주석 처리 - 배포 시 제거)
        # st.write(f"**DEBUG - Project root:** {project_root}")
        # st.write(f"**DEBUG - People path:** {people_path}")
        # st.write(f"**DEBUG - People exists:** {os.path.exists(people_path)}")
        # st.write(f"**DEBUG - Sensor path:** {sensor_path}")
        # st.write(f"**DEBUG - Sensor exists:** {os.path.exists(sensor_path)}")
        
        # CSV 로드
        people_df = pd.DataFrame()
        sensors_df = pd.DataFrame()
        
        if os.path.exists(people_path):
            people_df = pd.read_csv(people_path)
            # 컬럼명 정규화 (대소문자 통일)
            people_df.columns = people_df.columns.str.strip()
        
        if os.path.exists(sensor_path):
            sensors_df = pd.read_csv(sensor_path)
            # 컬럼명 정규화
            sensors_df.columns = sensors_df.columns.str.strip()
        
        return people_df, sensors_df
    
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame(), pd.DataFrame()

def render_regional_page():
    """지역별 상세 분석 페이지 - 완전 독립적"""
    
    st.title("📊 Regional Details")
    
    # 지역 선택
    col1, col2, col3 = st.columns([2, 2, 3])
    with col1:
        selected_region = st.selectbox(
            "Select Region",
            REGIONS,
            index=1  # Busan이 기본값 (데이터 있음)
        )
    
    # 독립적으로 데이터 로드
    people_df, sensors_df = load_data_independent(selected_region)
    
    if people_df.empty:
        st.warning(f"⚠️ No data available for {selected_region}")
        st.info("📌 Currently, only **Busan** has complete data (202 people, September 2025)")
        return
    
    # 디버깅: 컬럼 확인 (주석 처리 - 배포 시 제거)
    # st.write("**DEBUG - People columns:**", people_df.columns.tolist())
    # st.write("**DEBUG - Sensors columns:**", sensors_df.columns.tolist())
    # st.write("**DEBUG - Sensors shape:**", sensors_df.shape)
    # st.write("**DEBUG - First sensor PersonID:**", sensors_df['PersonID'].head() if 'PersonID' in sensors_df.columns else "PersonID not found")
    
    # 통계 계산
    total_people = len(people_df)
    
    # 안전도 분석 (자체 계산)
    safe_count = 0
    alert_count = 0
    danger_count = 0
    
    if not sensors_df.empty:
        for _, person in people_df.iterrows():
            try:
                person_id = person['PersonID']
                person_sensors = sensors_df[sensors_df['PersonID'] == person_id]
                
                if not person_sensors.empty:
                    # 최근 데이터로 안전도 판정
                    latest = person_sensors.iloc[-1]
                    bedroom_sum = latest['Bedroom_Night'] + latest['Bedroom_Morning'] + latest['Bedroom_Afternoon']
                    bathroom_sum = latest['Bathroom_Night'] + latest['Bathroom_Morning'] + latest['Bathroom_Afternoon']
                    
                    if bedroom_sum == 0 or bathroom_sum == 0:
                        danger_count += 1
                    elif bedroom_sum == 1 or bathroom_sum == 1:
                        alert_count += 1
                    else:
                        safe_count += 1
            except KeyError as e:
                st.error(f"Column error: {e}")
                st.write("Available columns in people:", people_df.columns.tolist())
                st.write("Available columns in sensors:", sensors_df.columns.tolist())
                return
    
    # 상단 통계 카드
    st.markdown(f"### 📍 {selected_region} Overview")
    
    card_col1, card_col2, card_col3, card_col4 = st.columns(4)
    
    with card_col1:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: white; margin: 0;'>{total_people}</h2>
            <p style='color: white; margin: 5px 0 0 0;'>Total Elderly</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col2:
        st.markdown(f"""
        <div style='background: {COLORS['safe']}; 
                    padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: white; margin: 0;'>{safe_count}</h2>
            <p style='color: white; margin: 5px 0 0 0;'>Safe</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col3:
        st.markdown(f"""
        <div style='background: {COLORS['alert']}; 
                    padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: white; margin: 0;'>{alert_count}</h2>
            <p style='color: white; margin: 5px 0 0 0;'>Alert</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col4:
        st.markdown(f"""
        <div style='background: {COLORS['danger']}; 
                    padding: 20px; border-radius: 10px; text-align: center;'>
            <h2 style='color: white; margin: 0;'>{danger_count}</h2>
            <p style='color: white; margin: 5px 0 0 0;'>Danger</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 2단 레이아웃
    left_col, right_col = st.columns([1, 1])
    
    with left_col:
        # 안전도 분포 도넛 차트
        st.markdown("#### 🎯 Safety Status Distribution")
        
        fig_donut = go.Figure(data=[go.Pie(
            labels=['Safe', 'Alert', 'Danger'],
            values=[safe_count, alert_count, danger_count],
            hole=0.5,
            marker=dict(colors=[COLORS['safe'], COLORS['alert'], COLORS['danger']]),
            textinfo='label+percent',
            textfont=dict(size=14)
        )])
        
        fig_donut.update_layout(
            showlegend=True,
            height=300,
            margin=dict(t=0, b=0, l=0, r=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        
        st.plotly_chart(fig_donut, use_container_width=True)
    
    with right_col:
        # 연령대 분포
        st.markdown("#### 👥 Age Distribution")
        
        people_df['Age'] = 2025 - people_df['BirthYear']
        age_bins = [0, 70, 75, 80, 85, 90, 150]
        age_labels = ['~69', '70-74', '75-79', '80-84', '85-89', '90+']
        people_df['AgeGroup'] = pd.cut(people_df['Age'], bins=age_bins, labels=age_labels)
        
        age_dist = people_df['AgeGroup'].value_counts().sort_index()
        
        fig_age = go.Figure(data=[go.Bar(
            x=age_dist.index.astype(str),
            y=age_dist.values,
            marker=dict(color=COLORS['accent']),
            text=age_dist.values,
            textposition='outside'
        )])
        
        fig_age.update_layout(
            height=300,
            margin=dict(t=0, b=0, l=0, r=0),
            xaxis_title="Age Group",
            yaxis_title="Count",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )
        
        st.plotly_chart(fig_age, use_container_width=True)
    
    # 개인별 리스트
    st.markdown("---")
    st.markdown("### 📋 Individual List")
    
    # 필터 옵션
    filter_col1, filter_col2 = st.columns([1, 3])
    with filter_col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Safe", "Alert", "Danger"]
        )
    
    # 개인별 안전도 계산
    person_status_list = []
    
    for _, person in people_df.iterrows():
        try:
            person_id = person['PersonID']
            person_sensors = sensors_df[sensors_df['PersonID'] == person_id]
            
            if person_sensors.empty:
                status = "No Data"
                color = "#999999"
            else:
                # 최근 데이터로 안전도 판정
                latest = person_sensors.iloc[-1]
                bedroom_sum = latest['Bedroom_Night'] + latest['Bedroom_Morning'] + latest['Bedroom_Afternoon']
                bathroom_sum = latest['Bathroom_Night'] + latest['Bathroom_Morning'] + latest['Bathroom_Afternoon']
                
                if bedroom_sum == 0 or bathroom_sum == 0:
                    status = "Danger"
                    color = COLORS['danger']
                elif bedroom_sum == 1 or bathroom_sum == 1:
                    status = "Alert"
                    color = COLORS['alert']
                else:
                    status = "Safe"
                    color = COLORS['safe']
            
            person_status_list.append({
                'PersonID': person_id,
                'Name': person['Name'],
                'Age': 2025 - person['BirthYear'],
                'Phone': person['Phone'],
                'Status': status,
                'Color': color
            })
        except Exception as e:
            st.error(f"Error processing person {person.get('Name', 'Unknown')}: {str(e)}")
            continue
    
    person_status_df = pd.DataFrame(person_status_list)
    
    # 필터 적용
    if status_filter != "All":
        person_status_df = person_status_df[person_status_df['Status'] == status_filter]
    
    # 테이블 표시
    st.markdown(f"**Total: {len(person_status_df)} people**")
    
    for idx, row in person_status_df.iterrows():
        bg_color = COLORS['bg_odd'] if idx % 2 == 0 else COLORS['bg_even']
        
        st.markdown(f"""
        <div style='background: {bg_color}; padding: 15px; border-radius: 8px; 
                    margin-bottom: 5px; display: flex; justify-content: space-between; align-items: center;'>
            <div>
                <strong style='font-size: 16px;'>{row['Name']}</strong>
                <span style='color: #666; margin-left: 10px;'>Age: {row['Age']}</span>
                <span style='color: #666; margin-left: 10px;'>📞 {row['Phone']}</span>
            </div>
            <div style='background: {row['Color']}; color: white; 
                        padding: 5px 15px; border-radius: 5px; font-weight: bold;'>
                {row['Status']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # 하단 정보
    st.markdown("---")
    st.info(f"""
    📌 **Data Period**: September 2025 (30 days)  
    🔄 **Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}  
    📊 **Total Records**: {len(sensors_df):,} sensor readings
    """)