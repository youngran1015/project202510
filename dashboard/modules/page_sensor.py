"""
Sensor Management Page - 센서 관리 (가상 데이터)
배터리, 통신 상태 모니터링
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import random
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

def generate_sensor_data(person_id, person_name):
    """개인당 4개 센서 가상 데이터 생성"""
    sensors = ['Bedroom', 'Bathroom', 'Kitchen', 'Door']
    sensor_data = []
    
    # PersonID 기반으로 시드 설정 (일관성 있는 랜덤)
    random.seed(person_id)
    
    for sensor in sensors:
        battery = random.randint(10, 100)
        
        # 배터리에 따른 통신 상태
        if battery < 20:
            comm_status = random.choice(['Warning', 'Error', 'Error'])
        elif battery < 40:
            comm_status = random.choice(['Normal', 'Warning'])
        else:
            comm_status = 'Normal'
        
        # 마지막 수신 시간
        if comm_status == 'Error':
            last_contact = random.randint(120, 1440)  # 2시간~24시간
        elif comm_status == 'Warning':
            last_contact = random.randint(30, 120)  # 30분~2시간
        else:
            last_contact = random.randint(1, 30)  # 1~30분
        
        sensor_data.append({
            'PersonID': person_id,
            'PersonName': person_name,
            'SensorType': sensor,
            'SensorID': f"{person_id}_{sensor}",
            'Battery': battery,
            'Status': comm_status,
            'LastContact': last_contact
        })
    
    return sensor_data

def render_sensor_page():
    """센서 관리 페이지"""
    
    st.title("⚙️ Sensor Management")
    st.markdown("### Battery & Communication Status Monitoring")
    
    # 지역 선택
    col1, col2 = st.columns([1, 3])
    with col1:
        selected_region = st.selectbox(
            "Select Region",
            REGIONS,
            index=1  # Busan 기본
        )
    
    # 해당 지역 사람들 로드
    people_df = load_region_people(selected_region)
    
    if people_df.empty:
        st.warning(f"No data available for {selected_region}")
        st.info("Currently, only **Busan** has complete data")
        return
    
    # 가상 센서 데이터 생성
    all_sensors = []
    for _, person in people_df.iterrows():
        sensors = generate_sensor_data(person['PersonID'], person['Name'])
        all_sensors.extend(sensors)
    
    sensor_df = pd.DataFrame(all_sensors)
    
    # 통계 계산
    total_sensors = len(sensor_df)
    normal_sensors = len(sensor_df[sensor_df['Status'] == 'Normal'])
    warning_sensors = len(sensor_df[sensor_df['Status'] == 'Warning'])
    error_sensors = len(sensor_df[sensor_df['Status'] == 'Error'])
    
    # 상단 통계 카드
    st.markdown(f"### 📊 {selected_region} Sensor Overview")
    
    card_col1, card_col2, card_col3, card_col4 = st.columns(4)
    
    with card_col1:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{total_sensors}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>Total Sensors</p>
            <p style='color: white; margin: 5px 0 0 0; font-size: 14px;'>{len(people_df)} People × 4</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col2:
        st.markdown(f"""
        <div style='background: {COLORS['safe']}; 
                    padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{normal_sensors}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>✅ Normal</p>
            <p style='color: white; margin: 5px 0 0 0; font-size: 14px;'>{normal_sensors/total_sensors*100:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col3:
        st.markdown(f"""
        <div style='background: {COLORS['alert']}; 
                    padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{warning_sensors}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>⚠️ Warning</p>
            <p style='color: white; margin: 5px 0 0 0; font-size: 14px;'>{warning_sensors/total_sensors*100:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
    
    with card_col4:
        st.markdown(f"""
        <div style='background: {COLORS['danger']}; 
                    padding: 30px; border-radius: 15px; text-align: center;'>
            <h1 style='color: white; margin: 0;'>{error_sensors}</h1>
            <p style='color: white; margin: 10px 0 0 0;'>🚨 Error</p>
            <p style='color: white; margin: 5px 0 0 0; font-size: 14px;'>{error_sensors/total_sensors*100:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 필터 옵션
    filter_col1, filter_col2 = st.columns([1, 3])
    with filter_col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Normal", "Warning", "Error", "Needs Replacement"]
        )
    
    # 필터 적용
    if status_filter == "Needs Replacement":
        filtered_df = sensor_df[(sensor_df['Battery'] < 20) | (sensor_df['Status'] == 'Error')]
    elif status_filter != "All":
        filtered_df = sensor_df[sensor_df['Status'] == status_filter]
    else:
        filtered_df = sensor_df
    
    # 배터리 낮은 순 정렬
    filtered_df = filtered_df.sort_values('Battery')
    
    # 센서 리스트 표시
    st.markdown(f"### 🔧 Sensor List ({len(filtered_df)} sensors)")
    
    if status_filter == "Needs Replacement":
        st.error(f"⚠️ **{len(filtered_df)} sensors need immediate attention**")
    
    # 테이블 형태로 표시
    for idx, row in filtered_df.iterrows():
        # 상태에 따른 색상
        if row['Status'] == 'Normal':
            status_color = COLORS['safe']
            status_icon = "✅"
        elif row['Status'] == 'Warning':
            status_color = COLORS['alert']
            status_icon = "⚠️"
        else:
            status_color = COLORS['danger']
            status_icon = "🚨"
        
        # 배터리 색상
        if row['Battery'] < 20:
            battery_color = COLORS['danger']
        elif row['Battery'] < 40:
            battery_color = COLORS['alert']
        else:
            battery_color = COLORS['safe']
        
        # 마지막 연결 시간 표시
        if row['LastContact'] < 60:
            last_contact_str = f"{row['LastContact']}분 전"
        elif row['LastContact'] < 1440:
            last_contact_str = f"{row['LastContact']//60}시간 전"
        else:
            last_contact_str = f"{row['LastContact']//1440}일 전"
        
        bg_color = COLORS['bg_odd'] if idx % 2 == 0 else COLORS['bg_even']
        
        # Streamlit 네이티브 방식
        with st.container():
            sensor_col1, sensor_col2, sensor_col3, sensor_col4, sensor_col5 = st.columns([2, 2, 1, 1, 1])
            
            with sensor_col1:
                st.markdown(f"**{row['PersonName']}**")
                st.caption(f"ID: {row['PersonID']}")
            
            with sensor_col2:
                st.markdown(f"📡 **{row['SensorType']}**")
                st.caption(f"Sensor ID: {row['SensorID']}")
            
            with sensor_col3:
                st.markdown(f"🔋 **{row['Battery']}%**")
                st.progress(row['Battery'] / 100)
            
            with sensor_col4:
                if row['Status'] == 'Normal':
                    st.success(f"{status_icon} {row['Status']}")
                elif row['Status'] == 'Warning':
                    st.warning(f"{status_icon} {row['Status']}")
                else:
                    st.error(f"{status_icon} {row['Status']}")
            
            with sensor_col5:
                st.info(f"📶 {last_contact_str}")
            
            st.markdown("---")
    
    # 하단 정보
    st.markdown("---")
    st.info(f"""
    📌 **Monitoring Period**: Real-time simulation  
    🔄 **Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M')}  
    🔧 **Maintenance**: Sensors with battery < 20% or communication errors need replacement  
    💡 **Note**: This is simulated data for demonstration purposes
    """)