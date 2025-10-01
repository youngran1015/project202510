# Silver Safe Mat System - Color Palette
# Design system for consistent UI styling

COLORS = {
    # 배경색 (홀수/짝수 번갈아)
    'bg_odd': '#FFFBEB',      # Light Cream (홀수 행)
    'bg_even': '#F3F4F6',     # Warm Gray (짝수 행)
    
    # 사이드바
    'sidebar': '#1E293B',     # Deep Navy Gray
    'sidebar_text': '#E5E7EB', # Light Gray
    
    # 메인 텍스트
    'text_main': '#374151',   # Dark Gray
    
    # 상태 색상 (Safe/Alert/Danger)
    'safe': '#28A745',        # Green
    'alert': '#FACC15',       # Sunshine Yellow  
    'danger': '#D94A45',      # Muted Red
    
    # 강조 색상
    'accent': '#FF6B1A',      # Bright Orange (사이드바 포인트)
    'optional': '#C5EAD8'     # Muted Mint
}

# 상태별 색상 매핑
STATUS_COLORS = {
    'Safe': COLORS['safe'],
    'Alert': COLORS['alert'],
    'Danger': COLORS['danger']
}

# 상태별 이모지
STATUS_EMOJIS = {
    'Safe': '🟢',
    'Alert': '🟡',
    'Danger': '🔴'
}

# 17개 시도 목록
REGIONS = [
    'Seoul', 'Busan', 'Daegu', 'Incheon', 'Gwangju', 'Daejeon', 'Ulsan', 'Sejong',
    'Gyeonggi', 'Gangwon', 'Chungbuk', 'Chungnam', 'Jeonbuk', 'Jeonnam', 
    'Gyeongbuk', 'Gyeongnam', 'Jeju'
]

# 영어 지역명 매핑 (국제 공모전용)
REGION_NAMES_EN = {
    'Seoul': 'Seoul Metropolitan City',
    'Busan': 'Busan Metropolitan City',
    'Daegu': 'Daegu Metropolitan City',
    'Incheon': 'Incheon Metropolitan City',
    'Gwangju': 'Gwangju Metropolitan City',
    'Daejeon': 'Daejeon Metropolitan City',
    'Ulsan': 'Ulsan Metropolitan City',
    'Sejong': 'Sejong Special Self-Governing City',
    'Gyeonggi': 'Gyeonggi Province',
    'Gangwon': 'Gangwon Province',
    'Chungbuk': 'North Chungcheong Province',
    'Chungnam': 'South Chungcheong Province',
    'Jeonbuk': 'North Jeolla Province',
    'Jeonnam': 'South Jeolla Province',
    'Gyeongbuk': 'North Gyeongsang Province',
    'Gyeongnam': 'South Gyeongsang Province',
    'Jeju': 'Jeju Special Self-Governing Province'
}

# 한국어 지역명 매핑 (임시 사용)
REGION_NAMES_KR = {
    'Seoul': '서울특별시',
    'Busan': '부산광역시',
    'Daegu': '대구광역시',
    'Incheon': '인천광역시',
    'Gwangju': '광주광역시',
    'Daejeon': '대전광역시',
    'Ulsan': '울산광역시',
    'Sejong': '세종특별자치시',
    'Gyeonggi': '경기도',
    'Gangwon': '강원도',
    'Chungbuk': '충청북도',
    'Chungnam': '충청남도',
    'Jeonbuk': '전라북도',
    'Jeonnam': '전라남도',
    'Gyeongbuk': '경상북도',
    'Gyeongnam': '경상남도',
    'Jeju': '제주특별자치도'
}