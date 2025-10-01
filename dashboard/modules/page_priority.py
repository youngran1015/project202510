"""
Priority Elderly Page - 위험군 집중 관리
Danger + Alert 대상자 모니터링 및 긴급 연락망 관리
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import os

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

def load_all_priority_data():
    """전국 17개 지역의 위험군 데이터 로드"""
    
    priority_list = []
    
    for region in REGIONS:
        try:
            # 프로젝트 루트 경로
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            
            if not os.path.exists(os.path.join(project_root, 'data')):
                project_root = os.getcwd()
            
            # 데이터 경로
            people_path = os.path.join(project_root, 'data', 'people', f'{region}_people.csv')
            sensor_path = os.path.join(project_root, 'data', 'sensors', f'{region}_2025-09.csv')
            
            if not os.path.exists(people_path) or not os.path.exists(sensor_path):
                continue
            
            # CSV 로드
            people_df = pd.read_csv(people_path)
            sensors_df = pd.read_csv(sensor_path)
            
            # 컬럼명 정규화
            people_df.columns = people_df.columns.str.strip()
            sensors_df.columns = sensors_df.columns.str.strip()
            
            # 각 개인별 안전도 판정
            for _, person in people_df.iterrows():
                person_id = person['PersonID']
                person_sensors = sensors_df[sensors_df['PersonID'] == person_id]
                
                if person_sensors.empty:
                    continue
                
                # 최근 데이터로 안전도 판정
                latest = person_sensors.iloc[-1]
                bedroom_sum = latest['Bedroom_Night'] + latest['Bedroom_Morning'] + latest['Bedroom_Afternoon']
                bathroom_sum = latest['Bathroom_Night'] + latest['Bathroom_Morning'] + latest['Bathroom_Afternoon']
                kitchen_sum = latest['Kitchen_Night'] + latest['Kitchen_Morning'] + latest['Kitchen_Afternoon']
                
                # 안전도 판정
                if bedroom_sum == 0 or bathroom_sum == 0:
                    status = "Danger"
                elif bedroom_sum == 1 or bathroom_sum == 1:
                    status = "Alert"
                else:
                    status = "Safe"
                
                # Danger 또는 Alert만 추가
                if status in ["Danger", "Alert"]:
                    priority_list.append({
                        'PersonID': person_id,
                        'Name': person['Name'],
                        'Age': 2025 - person['BirthYear'],
                        'Region': region,
                        'Phone': person['Phone'],
                        'FamilyPhone': person['FamilyPhone'],
                        'ManagerPhone': person['ManagerPhone'],
                        'NeighborPhone1': person['NeighborPhone1'],
                        'NeighborPhone2': person['NeighborPhone2'],
                        'Status': status,
                        'BedroomActivity': bedroom_sum,
                        'BathroomActivity': bathroom_sum,
                        'KitchenActivity': kitchen_sum,
                        'LastUpdate': latest['Date']
                    })
        
        except Exception as e:
            continue
    
    return pd.DataFrame(priority_list)

def render_priority_page():
    """위험군 관리 페이지"""
    
    st.title("🚨 Priority Elderly Management")
    st.markdown("### High-Risk Monitoring & Emergency Contact Network")
    
    # 전국 위험군 데이터 로드
    with st.spinner("Loading priority elderly data from all regions..."):
        priority_df = load_all_priority_data()
    
    if priority_df.empty:
        st.warning("No priority elderly data available")
        st.info("Currently monitoring Busan region with complete data")
        return
    
    # 통계 계산
    danger_df = priority_df[priority_df['Status'] == 'Danger']
    alert_df = priority_df[priority_df['Status'] == 'Alert']
    
    # 상단 통계 카드
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div style='background: {COLORS['danger']}; padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{len(danger_df)}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>🚨 Danger</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style='background: {COLORS['alert']}; padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{len(alert_df)}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>⚠️ Alert</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{len(priority_df)}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>📊 Total Priority</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 탭으로 구분
    tab1, tab2 = st.tabs(["🚨 Danger Group", "⚠️ Alert Group"])
    
    with tab1:
        st.markdown(f"### 🚨 Danger Group ({len(danger_df)} people)")
        st.markdown("**Immediate action required - No activity detected in critical areas**")
        
        if danger_df.empty:
            st.success("No individuals in danger status")
        else:
            render_priority_table(danger_df, "Danger")
    
    with tab2:
        st.markdown(f"### ⚠️ Alert Group ({len(alert_df)} people)")
        st.markdown("**Close monitoring recommended - Minimal activity detected**")
        
        if alert_df.empty:
            st.success("No individuals in alert status")
        else:
            render_priority_table(alert_df, "Alert")
    
    # 하단 정보
    st.markdown("---")
    st.info(f"""
    📌 **Monitoring Period**: September 2025  
    🔄 **Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}  
    🗺️ **Coverage**: {priority_df['Region'].nunique()} regions  
    📞 **Emergency Protocol**: Contact Family → Manager → Neighbors
    """)

def render_priority_table(df, status_type):
    """위험군 테이블 렌더링 - Streamlit 네이티브 방식"""
    
    color = COLORS['danger'] if status_type == "Danger" else COLORS['alert']
    bg_colors = [COLORS['bg_odd'], COLORS['bg_even']]
    
    for idx, row in df.iterrows():
        bg_color = bg_colors[idx % 2]
        
        # 컨테이너로 카드 만들기
        with st.container():
            # 헤더
            col_name, col_status = st.columns([3, 1])
            with col_name:
                st.markdown(f"**{row['Name']}**")
                st.caption(f"📍 {row['Region']} | 👤 Age {row['Age']} | 🆔 ID: {row['PersonID']}")
            with col_status:
                if status_type == "Danger":
                    st.error(f"🚨 {status_type.upper()}")
                else:
                    st.warning(f"⚠️ {status_type.upper()}")
            
            # 활동량
            st.markdown("**📊 Recent Activity:**")
            act_col1, act_col2, act_col3 = st.columns(3)
            with act_col1:
                st.text(f"🛏️ Bedroom: {row['BedroomActivity']}")
            with act_col2:
                st.text(f"🚿 Bathroom: {row['BathroomActivity']}")
            with act_col3:
                st.text(f"🍳 Kitchen: {row['KitchenActivity']}")
            
            # 연락망
            st.markdown("**📞 Emergency Contact Network:**")
            con_col1, con_col2 = st.columns(2)
            with con_col1:
                st.text(f"Personal: {row['Phone']}")
                st.text(f"Manager: {row['ManagerPhone']}")
            with con_col2:
                st.text(f"Family: {row['FamilyPhone']}")
                st.text(f"Neighbor 1: {row['NeighborPhone1']}")
            
            st.caption(f"Last updated: {row['LastUpdate']}")
            st.markdown("---")