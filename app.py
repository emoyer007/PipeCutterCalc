import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from fractions import Fraction

st.set_page_config(page_title="Pipe Cutting Depth Calculator", page_icon="🔧", layout="centered")

# Add wider sidebar for mobile and black background
st.markdown("""
    <style>
    /* Black background for entire app */
    .stApp {
        background-color: #000000 !important;
    }
    
    /* Sidebar sizing - balanced for usability */
    [data-testid="stSidebar"] {
        min-width: 280px !important;
        max-width: 320px !important;
    }
    
    /* Mobile sidebar - keep it usable without covering main content */
    @media (max-width: 768px) {
        [data-testid="stSidebar"] {
            min-width: 280px !important;
            max-width: 320px !important;
        }
    }
    
    /* Position watermark container to be centered on the form section */
    .input-section-container {
        position: relative !important;
    }
    
    /* Logo watermark styling - centered on form section */
    .logo-watermark {
        position: absolute !important;
        top: 50% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        width: 70% !important;
        max-width: 600px !important;
        z-index: 1 !important;
        pointer-events: none !important;
        opacity: 0.25 !important;
    }
    
    .logo-watermark img {
        width: 100% !important;
        height: auto !important;
        opacity: 1 !important;
        pointer-events: none !important;
    }
    </style>
""", unsafe_allow_html=True)

# Load watermark image data (to be inserted later in the form section)
import base64
import os

watermark_path = 'attached_assets/We Work Best Under Pressure (1)_1762783025305.png'
watermark_html = ""
if os.path.exists(watermark_path):
    with open(watermark_path, 'rb') as f:
        img_data = base64.b64encode(f.read()).decode()
    watermark_html = f'''
        <div class="logo-watermark">
            <img src="data:image/png;base64,{img_data}" style="width: 100%; height: auto;">
        </div>
    '''

# Initialize session state for pipe dimensions
if 'pipe_od' not in st.session_state:
    st.session_state.pipe_od = None
if 'pipe_id' not in st.session_state:
    st.session_state.pipe_id = None
if 'cutter_diameter' not in st.session_state:
    st.session_state.cutter_diameter = None

def parse_fractional_inches(value):
    """Convert fractional inch string to decimal (e.g., '1-1/4' -> 1.25, '5/8' -> 0.625)"""
    value = value.strip().strip('"')
    
    if '-' in value:
        parts = value.split('-')
        whole = int(parts[0])
        frac_str = parts[1]
        if '/' in frac_str:
            num, denom = frac_str.split('/')
            frac_val = float(num) / float(denom)
        else:
            frac_val = 0
        return whole + frac_val
    elif '/' in value:
        num, denom = value.split('/')
        return float(num) / float(denom)
    else:
        return float(value)

# Standard cutter diameter sizes (fractional display -> decimal value)
STANDARD_CUTTER_SIZES = {
    "5/8\"": 0.625, "7/8\"": 0.875, "1\"": 1.0, "1-1/4\"": 1.25, "1-3/4\"": 1.75,
    "1-7/8\"": 1.875, "2\"": 2.0, "2-1/4\"": 2.25, "2-3/8\"": 2.375, "2-1/2\"": 2.5,
    "2-3/4\"": 2.75, "3\"": 3.0, "3-1/4\"": 3.25, "3-1/2\"": 3.5, "3-1/16\"": 3.0625,
    "4\"": 4.0, "4-1/4\"": 4.25, "4-1/2\"": 4.5, "5\"": 5.0, "5-1/4\"": 5.25,
    "5-15/16\"": 5.9375, "7-1/4\"": 7.25, "7-1/2\"": 7.5, "7-7/8\"": 7.875,
    "9-1/4\"": 9.25, "9-1/2\"": 9.5, "9-7/8\"": 9.875, "11-1/4\"": 11.25,
    "11-1/2\"": 11.5, "11-13/16\"": 11.8125, "11-7/8\"": 11.875, "12-3/4\"": 12.75,
    "13-1/16\"": 13.0625, "14-5/8\"": 14.625, "15-1/16\"": 15.0625, "16-1/2\"": 16.5,
    "17\"": 17.0, "19\"": 19.0, "21\"": 21.0, "23\"": 23.0, "25\"": 25.0,
    "27\"": 27.0, "29\"": 29.0, "31\"": 31.0, "33\"": 33.0, "35\"": 35.0,
    "37\"": 37.0, "38-7/8\"": 38.875, "40-7/8\"": 40.875, "42-7/8\"": 42.875,
    "43\"": 43.0, "44-7/8\"": 44.875, "45\"": 45.0, "47\"": 47.0
}

def to_fraction_sixteenths(decimal_value):
    """Convert decimal to fraction in nearest 1/16th"""
    sixteenths = round(decimal_value * 16)
    whole = sixteenths // 16
    remainder = sixteenths % 16
    
    if remainder == 0:
        if whole == 0:
            return "0"
        return str(whole)
    
    # Simplify the fraction
    frac = Fraction(remainder, 16)
    
    if whole == 0:
        return f"{frac.numerator}/{frac.denominator}"
    else:
        return f"{whole} {frac.numerator}/{frac.denominator}"

st.title("🔧 Pipe Cutting Depth Calculator")
st.markdown("Calculate the cutting depth for a hole saw cutting through a pipe (radial cut)")

# Sidebar for unit selection
st.sidebar.header("Settings")
unit = st.sidebar.selectbox("Measurement Unit", ["Inches", "Millimeters"])
unit_label = "in" if unit == "Inches" else "mm"

# Pipe size reference
with st.sidebar.expander("📐 Pipe Size Reference"):
    pipe_type = st.selectbox("Select Pipe Type", [
        "Copper",
        "PVC",
        "C-900 PVC",
        "Stainless Steel",
        "Carbon Steel",
        "Ductile Iron (Class 350)"
    ])
    
    if pipe_type == "Copper":
        copper_type = st.selectbox("Select Type", [
            "Type K",
            "Type L",
            "Type M",
            "Type DWV"
        ])
        
        if copper_type == "Type K":
            st.markdown("""
            **Copper Type K (Thickest Wall)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.625 | 0.527 |
            | 3/4" | 0.875 | 0.745 |
            | 1" | 1.125 | 0.995 |
            | 1-1/4" | 1.375 | 1.245 |
            | 1-1/2" | 1.625 | 1.481 |
            | 2" | 2.125 | 1.959 |
            | 2-1/2" | 2.625 | 2.435 |
            | 3" | 3.125 | 2.907 |
            | 3-1/2" | 3.625 | 3.385 |
            | 4" | 4.125 | 3.857 |
            | 5" | 5.125 | 4.805 |
            | 6" | 6.125 | 5.741 |
            | 8" | 8.125 | 7.583 |
            | 10" | 10.125 | 9.449 |
            | 12" | 12.125 | 11.315 |
            """)
            
            # Size selector for Copper Type K
            copper_k_sizes = {
                "1/2\"": (0.625, 0.527), "3/4\"": (0.875, 0.745), "1\"": (1.125, 0.995),
                "1-1/4\"": (1.375, 1.245), "1-1/2\"": (1.625, 1.481), "2\"": (2.125, 1.959),
                "2-1/2\"": (2.625, 2.435), "3\"": (3.125, 2.907), "3-1/2\"": (3.625, 3.385),
                "4\"": (4.125, 3.857), "5\"": (5.125, 4.805), "6\"": (6.125, 5.741),
                "8\"": (8.125, 7.583), "10\"": (10.125, 9.449), "12\"": (12.125, 11.315)
            }
            selected_size = st.selectbox("Select a size to use:", list(copper_k_sizes.keys()), key="copper_k_size")
            if st.button("Use This Size", key="copper_k_btn"):
                st.session_state.pipe_od = copper_k_sizes[selected_size][0]
                st.session_state.pipe_id = copper_k_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={copper_k_sizes[selected_size][0]}, ID={copper_k_sizes[selected_size][1]}")
        
        elif copper_type == "Type L":
            st.markdown("""
            **Copper Type L (Medium Wall)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.625 | 0.545 |
            | 3/4" | 0.875 | 0.785 |
            | 1" | 1.125 | 1.025 |
            | 1-1/4" | 1.375 | 1.265 |
            | 1-1/2" | 1.625 | 1.505 |
            | 2" | 2.125 | 1.985 |
            | 2-1/2" | 2.625 | 2.465 |
            | 3" | 3.125 | 2.945 |
            | 3-1/2" | 3.625 | 3.425 |
            | 4" | 4.125 | 3.905 |
            | 5" | 5.125 | 4.875 |
            | 6" | 6.125 | 5.845 |
            | 8" | 8.125 | 7.725 |
            | 10" | 10.125 | 9.625 |
            | 12" | 12.125 | 11.565 |
            """)
            
            # Size selector for Copper Type L
            copper_l_sizes = {
                "1/2\"": (0.625, 0.545), "3/4\"": (0.875, 0.785), "1\"": (1.125, 1.025),
                "1-1/4\"": (1.375, 1.265), "1-1/2\"": (1.625, 1.505), "2\"": (2.125, 1.985),
                "2-1/2\"": (2.625, 2.465), "3\"": (3.125, 2.945), "3-1/2\"": (3.625, 3.425),
                "4\"": (4.125, 3.905), "5\"": (5.125, 4.875), "6\"": (6.125, 5.845),
                "8\"": (8.125, 7.725), "10\"": (10.125, 9.625), "12\"": (12.125, 11.565)
            }
            selected_size = st.selectbox("Select a size to use:", list(copper_l_sizes.keys()), key="copper_l_size")
            if st.button("Use This Size", key="copper_l_btn"):
                st.session_state.pipe_od = copper_l_sizes[selected_size][0]
                st.session_state.pipe_id = copper_l_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={copper_l_sizes[selected_size][0]}, ID={copper_l_sizes[selected_size][1]}")
        
        elif copper_type == "Type M":
            st.markdown("""
            **Copper Type M (Thin Wall)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.625 | 0.569 |
            | 3/4" | 0.875 | 0.811 |
            | 1" | 1.125 | 1.055 |
            | 1-1/4" | 1.375 | 1.291 |
            | 1-1/2" | 1.625 | 1.527 |
            | 2" | 2.125 | 2.009 |
            | 2-1/2" | 2.625 | 2.495 |
            | 3" | 3.125 | 2.981 |
            | 3-1/2" | 3.625 | 3.459 |
            | 4" | 4.125 | 3.935 |
            | 5" | 5.125 | 4.907 |
            | 6" | 6.125 | 5.881 |
            | 8" | 8.125 | 7.785 |
            | 10" | 10.125 | 9.701 |
            | 12" | 12.125 | 11.617 |
            """)
            
            # Size selector for Copper Type M
            copper_m_sizes = {
                "1/2\"": (0.625, 0.569), "3/4\"": (0.875, 0.811), "1\"": (1.125, 1.055),
                "1-1/4\"": (1.375, 1.291), "1-1/2\"": (1.625, 1.527), "2\"": (2.125, 2.009),
                "2-1/2\"": (2.625, 2.495), "3\"": (3.125, 2.981), "3-1/2\"": (3.625, 3.459),
                "4\"": (4.125, 3.935), "5\"": (5.125, 4.907), "6\"": (6.125, 5.881),
                "8\"": (8.125, 7.785), "10\"": (10.125, 9.701), "12\"": (12.125, 11.617)
            }
            selected_size = st.selectbox("Select a size to use:", list(copper_m_sizes.keys()), key="copper_m_size")
            if st.button("Use This Size", key="copper_m_btn"):
                st.session_state.pipe_od = copper_m_sizes[selected_size][0]
                st.session_state.pipe_id = copper_m_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={copper_m_sizes[selected_size][0]}, ID={copper_m_sizes[selected_size][1]}")
        
        elif copper_type == "Type DWV":
            st.markdown("""
            **Copper Type DWV (Thinnest Wall)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1-1/4" | 1.375 | 1.295 |
            | 1-1/2" | 1.625 | 1.541 |
            | 2" | 2.125 | 2.041 |
            | 2-1/2" | 2.625 | 2.541 |
            | 3" | 3.125 | 3.035 |
            | 3-1/2" | 3.625 | 3.535 |
            | 4" | 4.125 | 4.009 |
            | 5" | 5.125 | 4.981 |
            | 6" | 6.125 | 5.959 |
            | 8" | 8.125 | 7.907 |
            | 10" | 10.125 | 9.857 |
            | 12" | 12.125 | 11.805 |
            """)
            
            # Size selector for Copper Type DWV
            copper_dwv_sizes = {
                "1-1/4\"": (1.375, 1.295), "1-1/2\"": (1.625, 1.541), "2\"": (2.125, 2.041),
                "2-1/2\"": (2.625, 2.541), "3\"": (3.125, 3.035), "3-1/2\"": (3.625, 3.535),
                "4\"": (4.125, 4.009), "5\"": (5.125, 4.981), "6\"": (6.125, 5.959),
                "8\"": (8.125, 7.907), "10\"": (10.125, 9.857), "12\"": (12.125, 11.805)
            }
            selected_size = st.selectbox("Select a size to use:", list(copper_dwv_sizes.keys()), key="copper_dwv_size")
            if st.button("Use This Size", key="copper_dwv_btn"):
                st.session_state.pipe_od = copper_dwv_sizes[selected_size][0]
                st.session_state.pipe_id = copper_dwv_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={copper_dwv_sizes[selected_size][0]}, ID={copper_dwv_sizes[selected_size][1]}")
    
    elif pipe_type == "PVC":
        schedule = st.selectbox("Select Schedule", [
            "Schedule 40",
            "Schedule 80"
        ])
        
        if schedule == "Schedule 40":
            st.markdown("""
            **PVC Schedule 40 (ASTM D1785)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.622 |
            | 3/4" | 1.050 | 0.824 |
            | 1" | 1.315 | 1.049 |
            | 1-1/4" | 1.660 | 1.380 |
            | 1-1/2" | 1.900 | 1.610 |
            | 2" | 2.375 | 2.067 |
            | 2-1/2" | 2.875 | 2.469 |
            | 3" | 3.500 | 3.068 |
            | 4" | 4.500 | 4.026 |
            | 5" | 5.563 | 5.047 |
            | 6" | 6.625 | 6.065 |
            | 8" | 8.625 | 7.981 |
            | 10" | 10.750 | 10.020 |
            | 12" | 12.750 | 11.938 |
            | 14" | 14.000 | 13.126 |
            | 16" | 16.000 | 15.000 |
            """)
            
            # Size selector for PVC Schedule 40
            pvc_40_sizes = {
                '1/2\"': (0.84, 0.622),
                '3/4\"': (1.05, 0.824),
                '1\"': (1.315, 1.049),
                '1-1/4\"': (1.66, 1.38),
                '1-1/2\"': (1.9, 1.61),
                '2\"': (2.375, 2.067),
                '2-1/2\"': (2.875, 2.469),
                '3\"': (3.5, 3.068),
                '4\"': (4.5, 4.026),
                '5\"': (5.563, 5.047),
                '6\"': (6.625, 6.065),
                '8\"': (8.625, 7.981),
                '10\"': (10.75, 10.02),
                '12\"': (12.75, 11.938),
                '14\"': (14.0, 13.126),
                '16\"': (16.0, 15.0),
            }
            selected_size = st.selectbox("Select a size to use:", list(pvc_40_sizes.keys()), key="pvc_40_size")
            if st.button("Use This Size", key="pvc_40_btn"):
                st.session_state.pipe_od = pvc_40_sizes[selected_size][0]
                st.session_state.pipe_id = pvc_40_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={pvc_40_sizes[selected_size][0]}, ID={pvc_40_sizes[selected_size][1]}")

        
        elif schedule == "Schedule 80":
            st.markdown("""
            **PVC Schedule 80 (ASTM D1785)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.546 |
            | 3/4" | 1.050 | 0.742 |
            | 1" | 1.315 | 0.957 |
            | 1-1/4" | 1.660 | 1.278 |
            | 1-1/2" | 1.900 | 1.500 |
            | 2" | 2.375 | 1.939 |
            | 2-1/2" | 2.875 | 2.323 |
            | 3" | 3.500 | 2.900 |
            | 4" | 4.500 | 3.826 |
            | 5" | 5.563 | 4.813 |
            | 6" | 6.625 | 5.761 |
            | 8" | 8.625 | 7.625 |
            | 10" | 10.750 | 9.564 |
            | 12" | 12.750 | 11.376 |
            | 14" | 14.000 | 12.500 |
            | 16" | 16.000 | 14.314 |
            """)
            
            # Size selector for PVC Schedule 80
            pvc_80_sizes = {
                '1/2\"': (0.84, 0.546),
                '3/4\"': (1.05, 0.742),
                '1\"': (1.315, 0.957),
                '1-1/4\"': (1.66, 1.278),
                '1-1/2\"': (1.9, 1.5),
                '2\"': (2.375, 1.939),
                '2-1/2\"': (2.875, 2.323),
                '3\"': (3.5, 2.9),
                '4\"': (4.5, 3.826),
                '5\"': (5.563, 4.813),
                '6\"': (6.625, 5.761),
                '8\"': (8.625, 7.625),
                '10\"': (10.75, 9.564),
                '12\"': (12.75, 11.376),
                '14\"': (14.0, 12.5),
                '16\"': (16.0, 14.314),
            }
            selected_size = st.selectbox("Select a size to use:", list(pvc_80_sizes.keys()), key="pvc_80_size")
            if st.button("Use This Size", key="pvc_80_btn"):
                st.session_state.pipe_od = pvc_80_sizes[selected_size][0]
                st.session_state.pipe_id = pvc_80_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={pvc_80_sizes[selected_size][0]}, ID={pvc_80_sizes[selected_size][1]}")

    
    elif pipe_type == "C-900 PVC":
        dr_class = st.selectbox("Select DR Class", [
            "DR-14 (305 PSI)",
            "DR-18 (235 PSI)",
            "DR-21 (200 PSI)",
            "DR-25 (165 PSI)",
            "DR-32.5 (125 PSI)"
        ])
        
        if dr_class == "DR-14 (305 PSI)":
            st.markdown("""
            **C-900 PVC Pipe (DR-14, 305 PSI)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 4" | 4.800 | 4.114 |
            | 6" | 6.900 | 5.914 |
            | 8" | 9.050 | 7.758 |
            | 10" | 11.100 | 9.514 |
            | 12" | 13.200 | 11.314 |
            """)

            # Size selector for C-900 PVC DR-14
            c900_dr14_sizes = {
                "4\"": (4.800, 4.114), "6\"": (6.900, 5.914), "8\"": (9.050, 7.758),
                "10\"": (11.100, 9.514), "12\"": (13.200, 11.314)
            }
            selected_size = st.selectbox("Select a size to use:", list(c900_dr14_sizes.keys()), key="c900_dr14_size")
            if st.button("Use This Size", key="c900_dr14_btn"):
                st.session_state.pipe_od = c900_dr14_sizes[selected_size][0]
                st.session_state.pipe_id = c900_dr14_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={c900_dr14_sizes[selected_size][0]}, ID={c900_dr14_sizes[selected_size][1]}")

        elif dr_class == "DR-18 (235 PSI)":
            st.markdown("""
            **C-900 PVC Pipe (DR-18, 235 PSI)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 4" | 4.800 | 4.270 |
            | 6" | 6.900 | 6.130 |
            | 8" | 9.050 | 8.040 |
            | 10" | 11.100 | 9.870 |
            | 12" | 13.200 | 11.730 |
            | 14" | 15.300 | 13.600 |
            | 16" | 17.400 | 15.470 |
            | 18" | 19.500 | 17.330 |
            | 20" | 21.600 | 19.200 |
            | 24" | 25.800 | 22.930 |
            """)
            
            # Size selector for C-900 PVC DR-18
            c900_dr18_sizes = {
                "4\"": (4.800, 4.270), "6\"": (6.900, 6.130), "8\"": (9.050, 8.040),
                "10\"": (11.100, 9.870), "12\"": (13.200, 11.730), "14\"": (15.300, 13.600),
                "16\"": (17.400, 15.470), "18\"": (19.500, 17.330), "20\"": (21.600, 19.200),
                "24\"": (25.800, 22.930)
            }
            selected_size = st.selectbox("Select a size to use:", list(c900_dr18_sizes.keys()), key="c900_dr18_size")
            if st.button("Use This Size", key="c900_dr18_btn"):
                st.session_state.pipe_od = c900_dr18_sizes[selected_size][0]
                st.session_state.pipe_id = c900_dr18_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={c900_dr18_sizes[selected_size][0]}, ID={c900_dr18_sizes[selected_size][1]}")
        
        elif dr_class == "DR-21 (200 PSI)":
            st.markdown("""
            **C-900 PVC Pipe (DR-21, 200 PSI)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 4" | 4.800 | 4.340 |
            | 6" | 6.900 | 6.240 |
            | 8" | 9.050 | 8.190 |
            | 10" | 11.100 | 10.040 |
            | 12" | 13.200 | 11.940 |
            | 14" | 15.300 | 13.840 |
            | 16" | 17.400 | 15.740 |
            | 18" | 19.500 | 17.640 |
            | 20" | 21.600 | 19.540 |
            | 24" | 25.800 | 23.340 |
            """)
            
            # Size selector for C-900 PVC DR-21
            c900_dr21_sizes = {
                "4\"": (4.800, 4.340), "6\"": (6.900, 6.240), "8\"": (9.050, 8.190),
                "10\"": (11.100, 10.040), "12\"": (13.200, 11.940), "14\"": (15.300, 13.840),
                "16\"": (17.400, 15.740), "18\"": (19.500, 17.640), "20\"": (21.600, 19.540),
                "24\"": (25.800, 23.340)
            }
            selected_size = st.selectbox("Select a size to use:", list(c900_dr21_sizes.keys()), key="c900_dr21_size")
            if st.button("Use This Size", key="c900_dr21_btn"):
                st.session_state.pipe_od = c900_dr21_sizes[selected_size][0]
                st.session_state.pipe_id = c900_dr21_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={c900_dr21_sizes[selected_size][0]}, ID={c900_dr21_sizes[selected_size][1]}")
        
        elif dr_class == "DR-25 (165 PSI)":
            st.markdown("""
            **C-900 PVC Pipe (DR-25, 165 PSI)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 4" | 4.800 | 4.420 |
            | 6" | 6.900 | 6.350 |
            | 8" | 9.050 | 8.330 |
            | 10" | 11.100 | 10.210 |
            | 12" | 13.200 | 12.140 |
            | 14" | 15.300 | 14.080 |
            | 16" | 17.400 | 16.010 |
            | 18" | 19.500 | 17.940 |
            | 20" | 21.600 | 19.870 |
            | 24" | 25.800 | 23.740 |
            """)

            # Size selector for C-900 PVC DR-25
            c900_dr25_sizes = {
                "4\"": (4.800, 4.420), "6\"": (6.900, 6.350), "8\"": (9.050, 8.330),
                "10\"": (11.100, 10.210), "12\"": (13.200, 12.140), "14\"": (15.300, 14.080),
                "16\"": (17.400, 16.010), "18\"": (19.500, 17.940), "20\"": (21.600, 19.870),
                "24\"": (25.800, 23.740)
            }
            selected_size = st.selectbox("Select a size to use:", list(c900_dr25_sizes.keys()), key="c900_dr25_size")
            if st.button("Use This Size", key="c900_dr25_btn"):
                st.session_state.pipe_od = c900_dr25_sizes[selected_size][0]
                st.session_state.pipe_id = c900_dr25_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={c900_dr25_sizes[selected_size][0]}, ID={c900_dr25_sizes[selected_size][1]}")

        elif dr_class == "DR-32.5 (125 PSI)":
            st.markdown("""
            **C-900 PVC Pipe (DR-32.5, 125 PSI)**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 4" | 4.800 | 4.500 |
            | 6" | 6.900 | 6.480 |
            | 8" | 9.050 | 8.490 |
            | 10" | 11.100 | 10.420 |
            | 12" | 13.200 | 12.390 |
            | 14" | 15.300 | 14.360 |
            | 16" | 17.400 | 16.330 |
            | 18" | 19.500 | 18.300 |
            | 20" | 21.600 | 20.270 |
            | 24" | 25.800 | 24.210 |
            """)

            # Size selector for C-900 PVC DR-32.5
            c900_dr325_sizes = {
                "4\"": (4.800, 4.500), "6\"": (6.900, 6.480), "8\"": (9.050, 8.490),
                "10\"": (11.100, 10.420), "12\"": (13.200, 12.390), "14\"": (15.300, 14.360),
                "16\"": (17.400, 16.330), "18\"": (19.500, 18.300), "20\"": (21.600, 20.270),
                "24\"": (25.800, 24.210)
            }
            selected_size = st.selectbox("Select a size to use:", list(c900_dr325_sizes.keys()), key="c900_dr325_size")
            if st.button("Use This Size", key="c900_dr325_btn"):
                st.session_state.pipe_od = c900_dr325_sizes[selected_size][0]
                st.session_state.pipe_id = c900_dr325_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={c900_dr325_sizes[selected_size][0]}, ID={c900_dr325_sizes[selected_size][1]}")

    elif pipe_type == "Stainless Steel":
        schedule = st.selectbox("Select Schedule", [
            "Schedule 5S",
            "Schedule 10S",
            "Schedule 40S",
            "Schedule 80S"
        ])
        
        if schedule == "Schedule 5S":
            st.markdown("""
            **Stainless Steel Schedule 5S**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.710 |
            | 3/4" | 1.050 | 0.920 |
            | 1" | 1.315 | 1.185 |
            | 1-1/4" | 1.660 | 1.530 |
            | 1-1/2" | 1.900 | 1.770 |
            | 2" | 2.375 | 2.245 |
            | 2-1/2" | 2.875 | 2.709 |
            | 3" | 3.500 | 3.334 |
            | 3-1/2" | 4.000 | 3.834 |
            | 4" | 4.500 | 4.334 |
            | 5" | 5.563 | 5.345 |
            | 6" | 6.625 | 6.407 |
            | 8" | 8.625 | 8.407 |
            | 10" | 10.750 | 10.482 |
            | 12" | 12.750 | 12.438 |
            | 14" | 14.000 | 13.688 |
            | 16" | 16.000 | 15.670 |
            | 18" | 18.000 | 17.670 |
            | 20" | 20.000 | 19.624 |
            | 22" | 22.000 | 21.624 |
            | 24" | 24.000 | 23.564 |
            | 26" | 26.000 | 25.500 |
            | 28" | 28.000 | 27.500 |
            | 30" | 30.000 | 29.500 |
            | 32" | 32.000 | 31.500 |
            | 34" | 34.000 | 33.500 |
            | 36" | 36.000 | 35.500 |
            | 42" | 42.000 | 41.500 |
            | 48" | 48.000 | 47.500 |
            | 60" | 60.000 | 59.500 |
            """)

            # Size selector for Stainless Steel Schedule 5S
            ss_5s_sizes = {
                "1/2\"": (0.840, 0.710), "3/4\"": (1.050, 0.920), "1\"": (1.315, 1.185),
                "1-1/4\"": (1.660, 1.530), "1-1/2\"": (1.900, 1.770), "2\"": (2.375, 2.245),
                "2-1/2\"": (2.875, 2.709), "3\"": (3.500, 3.334), "3-1/2\"": (4.000, 3.834),
                "4\"": (4.500, 4.334), "5\"": (5.563, 5.345), "6\"": (6.625, 6.407),
                "8\"": (8.625, 8.407), "10\"": (10.750, 10.482), "12\"": (12.750, 12.438),
                "14\"": (14.000, 13.688), "16\"": (16.000, 15.670), "18\"": (18.000, 17.670),
                "20\"": (20.000, 19.624), "22\"": (22.000, 21.624), "24\"": (24.000, 23.564),
                "26\"": (26.000, 25.500), "28\"": (28.000, 27.500), "30\"": (30.000, 29.500),
                "32\"": (32.000, 31.500), "34\"": (34.000, 33.500), "36\"": (36.000, 35.500),
                "42\"": (42.000, 41.500), "48\"": (48.000, 47.500), "60\"": (60.000, 59.500)
            }
            selected_size = st.selectbox("Select a size to use:", list(ss_5s_sizes.keys()), key="ss_5s_size")
            if st.button("Use This Size", key="ss_5s_btn"):
                st.session_state.pipe_od = ss_5s_sizes[selected_size][0]
                st.session_state.pipe_id = ss_5s_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={ss_5s_sizes[selected_size][0]}, ID={ss_5s_sizes[selected_size][1]}")

        elif schedule == "Schedule 10S":
            st.markdown("""
            **Stainless Steel Schedule 10S**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.674 |
            | 3/4" | 1.050 | 0.884 |
            | 1" | 1.315 | 1.097 |
            | 1-1/4" | 1.660 | 1.442 |
            | 1-1/2" | 1.900 | 1.682 |
            | 2" | 2.375 | 2.157 |
            | 2-1/2" | 2.875 | 2.635 |
            | 3" | 3.500 | 3.260 |
            | 3-1/2" | 4.000 | 3.760 |
            | 4" | 4.500 | 4.260 |
            | 5" | 5.563 | 5.295 |
            | 6" | 6.625 | 6.357 |
            | 8" | 8.625 | 8.329 |
            | 10" | 10.750 | 10.420 |
            | 12" | 12.750 | 12.390 |
            | 14" | 14.000 | 13.624 |
            | 16" | 16.000 | 15.624 |
            | 18" | 18.000 | 17.624 |
            | 20" | 20.000 | 19.564 |
            | 22" | 22.000 | 21.564 |
            | 24" | 24.000 | 23.500 |
            | 26" | 26.000 | 25.376 |
            | 28" | 28.000 | 27.376 |
            | 30" | 30.000 | 29.376 |
            | 32" | 32.000 | 31.376 |
            | 34" | 34.000 | 33.312 |
            | 36" | 36.000 | 35.312 |
            | 42" | 42.000 | 41.312 |
            | 48" | 48.000 | 47.250 |
            | 60" | 60.000 | 59.250 |
            """)

            # Size selector for Stainless Steel Schedule 10S
            ss_10s_sizes = {
                "1/2\"": (0.840, 0.674), "3/4\"": (1.050, 0.884), "1\"": (1.315, 1.097),
                "1-1/4\"": (1.660, 1.442), "1-1/2\"": (1.900, 1.682), "2\"": (2.375, 2.157),
                "2-1/2\"": (2.875, 2.635), "3\"": (3.500, 3.260), "3-1/2\"": (4.000, 3.760),
                "4\"": (4.500, 4.260), "5\"": (5.563, 5.295), "6\"": (6.625, 6.357),
                "8\"": (8.625, 8.329), "10\"": (10.750, 10.420), "12\"": (12.750, 12.390),
                "14\"": (14.000, 13.624), "16\"": (16.000, 15.624), "18\"": (18.000, 17.624),
                "20\"": (20.000, 19.564), "22\"": (22.000, 21.564), "24\"": (24.000, 23.500),
                "26\"": (26.000, 25.376), "28\"": (28.000, 27.376), "30\"": (30.000, 29.376),
                "32\"": (32.000, 31.376), "34\"": (34.000, 33.312), "36\"": (36.000, 35.312),
                "42\"": (42.000, 41.312), "48\"": (48.000, 47.250), "60\"": (60.000, 59.250)
            }
            selected_size = st.selectbox("Select a size to use:", list(ss_10s_sizes.keys()), key="ss_10s_size")
            if st.button("Use This Size", key="ss_10s_btn"):
                st.session_state.pipe_od = ss_10s_sizes[selected_size][0]
                st.session_state.pipe_id = ss_10s_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={ss_10s_sizes[selected_size][0]}, ID={ss_10s_sizes[selected_size][1]}")

        elif schedule == "Schedule 40S":
            st.markdown("""
            **Stainless Steel Schedule 40S**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.622 |
            | 3/4" | 1.050 | 0.824 |
            | 1" | 1.315 | 1.049 |
            | 1-1/4" | 1.660 | 1.380 |
            | 1-1/2" | 1.900 | 1.610 |
            | 2" | 2.375 | 2.067 |
            | 2-1/2" | 2.875 | 2.469 |
            | 3" | 3.500 | 3.068 |
            | 3-1/2" | 4.000 | 3.548 |
            | 4" | 4.500 | 4.026 |
            | 5" | 5.563 | 5.047 |
            | 6" | 6.625 | 6.065 |
            | 8" | 8.625 | 7.981 |
            | 10" | 10.750 | 10.020 |
            | 12" | 12.750 | 11.938 |
            | 14" | 14.000 | 13.250 |
            | 16" | 16.000 | 15.250 |
            | 18" | 18.000 | 17.250 |
            | 20" | 20.000 | 19.250 |
            | 22" | 22.000 | 21.250 |
            | 24" | 24.000 | 23.250 |
            | 28" | 28.000 | 26.750 |
            | 30" | 30.000 | 28.750 |
            | 32" | 32.000 | 30.750 |
            | 34" | 34.000 | 32.750 |
            | 36" | 36.000 | 34.750 |
            | 42" | 42.000 | 40.750 |
            | 48" | 48.000 | 46.750 |
            | 60" | 60.000 | 58.750 |
            """)

            # Size selector for Stainless Steel Schedule 40S
            ss_40s_sizes = {
                "1/2\"": (0.840, 0.622), "3/4\"": (1.050, 0.824), "1\"": (1.315, 1.049),
                "1-1/4\"": (1.660, 1.380), "1-1/2\"": (1.900, 1.610), "2\"": (2.375, 2.067),
                "2-1/2\"": (2.875, 2.469), "3\"": (3.500, 3.068), "3-1/2\"": (4.000, 3.548),
                "4\"": (4.500, 4.026), "5\"": (5.563, 5.047), "6\"": (6.625, 6.065),
                "8\"": (8.625, 7.981), "10\"": (10.750, 10.020), "12\"": (12.750, 11.938),
                "14\"": (14.000, 13.250), "16\"": (16.000, 15.250), "18\"": (18.000, 17.250),
                "20\"": (20.000, 19.250), "22\"": (22.000, 21.250), "24\"": (24.000, 23.250),
                "28\"": (28.000, 26.750), "30\"": (30.000, 28.750), "32\"": (32.000, 30.750),
                "34\"": (34.000, 32.750), "36\"": (36.000, 34.750), "42\"": (42.000, 40.750),
                "48\"": (48.000, 46.750), "60\"": (60.000, 58.750)
            }
            selected_size = st.selectbox("Select a size to use:", list(ss_40s_sizes.keys()), key="ss_40s_size")
            if st.button("Use This Size", key="ss_40s_btn"):
                st.session_state.pipe_od = ss_40s_sizes[selected_size][0]
                st.session_state.pipe_id = ss_40s_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={ss_40s_sizes[selected_size][0]}, ID={ss_40s_sizes[selected_size][1]}")

        elif schedule == "Schedule 80S":
            st.markdown("""
            **Stainless Steel Schedule 80S**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.546 |
            | 3/4" | 1.050 | 0.742 |
            | 1" | 1.315 | 0.957 |
            | 1-1/4" | 1.660 | 1.278 |
            | 1-1/2" | 1.900 | 1.500 |
            | 2" | 2.375 | 1.939 |
            | 2-1/2" | 2.875 | 2.323 |
            | 3" | 3.500 | 2.900 |
            | 3-1/2" | 4.000 | 3.364 |
            | 4" | 4.500 | 3.826 |
            | 5" | 5.563 | 4.813 |
            | 6" | 6.625 | 5.761 |
            | 8" | 8.625 | 7.625 |
            | 10" | 10.750 | 9.564 |
            | 12" | 12.750 | 11.376 |
            | 14" | 14.000 | 12.814 |
            | 16" | 16.000 | 14.688 |
            | 18" | 18.000 | 16.500 |
            | 20" | 20.000 | 18.376 |
            | 22" | 22.000 | 20.250 |
            | 24" | 24.000 | 22.064 |
            | 32" | 32.000 | 30.624 |
            | 34" | 34.000 | 32.624 |
            | 36" | 36.000 | 34.500 |
            | 42" | 42.000 | 40.500 |
            | 48" | 48.000 | 46.314 |
            """)

            # Size selector for Stainless Steel Schedule 80S
            ss_80s_sizes = {
                "1/2\"": (0.840, 0.546), "3/4\"": (1.050, 0.742), "1\"": (1.315, 0.957),
                "1-1/4\"": (1.660, 1.278), "1-1/2\"": (1.900, 1.500), "2\"": (2.375, 1.939),
                "2-1/2\"": (2.875, 2.323), "3\"": (3.500, 2.900), "3-1/2\"": (4.000, 3.364),
                "4\"": (4.500, 3.826), "5\"": (5.563, 4.813), "6\"": (6.625, 5.761),
                "8\"": (8.625, 7.625), "10\"": (10.750, 9.564), "12\"": (12.750, 11.376),
                "14\"": (14.000, 12.814), "16\"": (16.000, 14.688), "18\"": (18.000, 16.500),
                "20\"": (20.000, 18.376), "22\"": (22.000, 20.250), "24\"": (24.000, 22.064),
                "32\"": (32.000, 30.624), "34\"": (34.000, 32.624), "36\"": (36.000, 34.500),
                "42\"": (42.000, 40.500), "48\"": (48.000, 46.314)
            }
            selected_size = st.selectbox("Select a size to use:", list(ss_80s_sizes.keys()), key="ss_80s_size")
            if st.button("Use This Size", key="ss_80s_btn"):
                st.session_state.pipe_od = ss_80s_sizes[selected_size][0]
                st.session_state.pipe_id = ss_80s_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={ss_80s_sizes[selected_size][0]}, ID={ss_80s_sizes[selected_size][1]}")

    
    elif pipe_type == "Carbon Steel":
        schedule = st.selectbox("Select Schedule", [
            "Schedule 40",
            "Schedule 80"
        ])
        
        if schedule == "Schedule 40":
            st.markdown("""
            **Carbon Steel Schedule 40**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.622 |
            | 3/4" | 1.050 | 0.824 |
            | 1" | 1.315 | 1.049 |
            | 1-1/2" | 1.900 | 1.610 |
            | 2" | 2.375 | 2.067 |
            | 3" | 3.500 | 3.068 |
            | 4" | 4.500 | 4.026 |
            | 6" | 6.625 | 6.065 |
            | 8" | 8.625 | 7.981 |
            | 10" | 10.750 | 10.020 |
            | 12" | 12.750 | 11.938 |
            | 14" | 14.000 | 13.126 |
            | 16" | 16.000 | 15.000 |
            | 18" | 18.000 | 16.876 |
            | 20" | 20.000 | 18.814 |
            | 24" | 24.000 | 22.626 |
            | 30" | 30.000 | 28.750 |
            | 36" | 36.000 | 34.500 |
            | 42" | 42.000 | 41.000 |
            | 48" | 48.000 | 47.000 |
            | 54" | 54.000 | 53.000 |
            | 60" | 60.000 | 59.000 |
            """)

            # Size selector for Carbon Steel Schedule 40
            cs_40_sizes = {
                "1/2\"": (0.840, 0.622), "3/4\"": (1.050, 0.824), "1\"": (1.315, 1.049),
                "1-1/2\"": (1.900, 1.610), "2\"": (2.375, 2.067), "3\"": (3.500, 3.068),
                "4\"": (4.500, 4.026), "6\"": (6.625, 6.065), "8\"": (8.625, 7.981),
                "10\"": (10.750, 10.020), "12\"": (12.750, 11.938), "14\"": (14.000, 13.126),
                "16\"": (16.000, 15.000), "18\"": (18.000, 16.876), "20\"": (20.000, 18.814),
                "24\"": (24.000, 22.626), "30\"": (30.000, 28.750), "36\"": (36.000, 34.500),
                "42\"": (42.000, 41.000), "48\"": (48.000, 47.000), "54\"": (54.000, 53.000),
                "60\"": (60.000, 59.000)
            }
            selected_size = st.selectbox("Select a size to use:", list(cs_40_sizes.keys()), key="cs_40_size")
            if st.button("Use This Size", key="cs_40_btn"):
                st.session_state.pipe_od = cs_40_sizes[selected_size][0]
                st.session_state.pipe_id = cs_40_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={cs_40_sizes[selected_size][0]}, ID={cs_40_sizes[selected_size][1]}")

        elif schedule == "Schedule 80":
            st.markdown("""
            **Carbon Steel Schedule 80**
            
            | Size | OD (in) | ID (in) |
            |------|---------|---------|
            | 1/2" | 0.840 | 0.546 |
            | 3/4" | 1.050 | 0.742 |
            | 1" | 1.315 | 0.957 |
            | 1-1/4" | 1.660 | 1.278 |
            | 1-1/2" | 1.900 | 1.500 |
            | 2" | 2.375 | 1.939 |
            | 2-1/2" | 2.875 | 2.323 |
            | 3" | 3.500 | 2.900 |
            | 3-1/2" | 4.000 | 3.364 |
            | 4" | 4.500 | 3.826 |
            | 5" | 5.563 | 4.813 |
            | 6" | 6.625 | 5.761 |
            | 8" | 8.625 | 7.625 |
            | 10" | 10.750 | 9.562 |
            | 12" | 12.750 | 11.374 |
            | 14" | 14.000 | 12.500 |
            | 16" | 16.000 | 14.312 |
            | 18" | 18.000 | 16.124 |
            | 20" | 20.000 | 17.938 |
            | 22" | 22.000 | 19.750 |
            | 24" | 24.000 | 21.562 |
            | 26" | 26.000 | 23.376 |
            | 28" | 28.000 | 25.188 |
            | 30" | 30.000 | 27.000 |
            | 32" | 32.000 | 28.812 |
            | 34" | 34.000 | 30.624 |
            | 36" | 36.000 | 32.438 |
            | 42" | 42.000 | 37.876 |
            | 48" | 48.000 | 43.312 |
            | 54" | 54.000 | 48.750 |
            | 60" | 60.000 | 54.188 |
            """)

            # Size selector for Carbon Steel Schedule 80
            cs_80_sizes = {
                "1/2\"": (0.840, 0.546), "3/4\"": (1.050, 0.742), "1\"": (1.315, 0.957),
                "1-1/4\"": (1.660, 1.278), "1-1/2\"": (1.900, 1.500), "2\"": (2.375, 1.939),
                "2-1/2\"": (2.875, 2.323), "3\"": (3.500, 2.900), "3-1/2\"": (4.000, 3.364),
                "4\"": (4.500, 3.826), "5\"": (5.563, 4.813), "6\"": (6.625, 5.761),
                "8\"": (8.625, 7.625), "10\"": (10.750, 9.564), "12\"": (12.750, 11.376),
                "14\"": (14.000, 12.500), "16\"": (16.000, 14.312), "18\"": (18.000, 16.124),
                "20\"": (20.000, 17.938), "22\"": (22.000, 19.750), "24\"": (24.000, 21.562),
                "26\"": (26.000, 23.376), "28\"": (28.000, 25.188), "30\"": (30.000, 27.000),
                "32\"": (32.000, 28.812), "34\"": (34.000, 30.624), "36\"": (36.000, 32.438),
                "42\"": (42.000, 37.876), "48\"": (48.000, 43.312), "54\"": (54.000, 48.750),
                "60\"": (60.000, 54.188)
            }
            selected_size = st.selectbox("Select a size to use:", list(cs_80_sizes.keys()), key="cs_80_size")
            if st.button("Use This Size", key="cs_80_btn"):
                st.session_state.pipe_od = cs_80_sizes[selected_size][0]
                st.session_state.pipe_id = cs_80_sizes[selected_size][1]
                st.success(f"✓ Set to {selected_size}: OD={cs_80_sizes[selected_size][0]}, ID={cs_80_sizes[selected_size][1]}")

    elif pipe_type == "Ductile Iron (Class 350)":
        st.markdown("""
        **Ductile Iron Class 350 (Unlined)**
        
        | Size | OD (in) | ID (in) |
        |------|---------|---------|
        | 3" | 3.960 | 3.460 |
        | 4" | 4.800 | 4.300 |
        | 6" | 6.900 | 6.400 |
        | 8" | 9.050 | 8.550 |
        | 10" | 11.100 | 10.580 |
        | 12" | 13.200 | 12.640 |
        | 14" | 15.300 | 14.680 |
        | 16" | 17.400 | 16.720 |
        | 18" | 19.500 | 18.780 |
        | 20" | 21.600 | 20.840 |
        | 24" | 25.800 | 24.940 |
        """)
        
        # Size selector for Ductile Iron Class 350
        di_sizes = {
            "3\"": (3.960, 3.460), "4\"": (4.800, 4.300), "6\"": (6.900, 6.400),
            "8\"": (9.050, 8.550), "10\"": (11.100, 10.580), "12\"": (13.200, 12.640),
            "14\"": (15.300, 14.680), "16\"": (17.400, 16.720), "18\"": (19.500, 18.780),
            "20\"": (21.600, 20.840), "24\"": (25.800, 24.940)
        }
        selected_size = st.selectbox("Select a size to use:", list(di_sizes.keys()), key="di_size")
        if st.button("Use This Size", key="di_btn"):
            st.session_state.pipe_od = di_sizes[selected_size][0]
            st.session_state.pipe_id = di_sizes[selected_size][1]
            st.success(f"✓ Set to {selected_size}: OD={di_sizes[selected_size][0]}, ID={di_sizes[selected_size][1]}")

    st.caption("Select a pipe type to view standard sizes")
    
    # Cutter diameter standard sizes selector
    st.markdown("---")  # Add separator
    st.markdown("**Standard Cutter Diameter**")
    cutter_size_options = ["Select a standard size..."] + list(STANDARD_CUTTER_SIZES.keys())
    selected_cutter = st.selectbox(
        "Choose a standard cutter size:",
        cutter_size_options,
        key="cutter_selector"
    )
    
    if selected_cutter != "Select a standard size...":
        cutter_value_inches = STANDARD_CUTTER_SIZES[selected_cutter]
        # Convert to millimeters if needed
        if unit == "Millimeters":
            st.session_state.cutter_diameter = cutter_value_inches * 25.4
        else:
            st.session_state.cutter_diameter = cutter_value_inches
        st.success(f"✓ Set cutter to {selected_cutter} ({st.session_state.cutter_diameter:.3f} {unit_label})")

# Input section with watermark container
st.markdown('<div class="input-section-container">', unsafe_allow_html=True)

# Insert watermark inside the form container
if watermark_html:
    st.markdown(watermark_html, unsafe_allow_html=True)

st.header("Enter Pipe and Cutter Dimensions")

with st.form(key="calculation_form"):
    col1, col2 = st.columns(2)

    with col1:
        # Use session state values if available, otherwise use defaults
        default_od = st.session_state.pipe_od if st.session_state.pipe_od is not None else (2.5 if unit == "Inches" else 65.0)
        default_id = st.session_state.pipe_id if st.session_state.pipe_id is not None else (2.0 if unit == "Inches" else 50.0)
        
        pipe_od = st.number_input(
            f"Pipe Outside Diameter ({unit_label})",
            min_value=0.0,
            value=default_od,
            step=0.001 if unit == "Inches" else 0.1,
            format="%.3f",
            help="The outer diameter of the pipe"
        )
        
        pipe_id = st.number_input(
            f"Pipe Inside Diameter ({unit_label})",
            min_value=0.0,
            value=default_id,
            step=0.001 if unit == "Inches" else 0.1,
            format="%.3f",
            help="The inner diameter of the pipe"
        )

    with col2:
        # Use session state value if set from cutter selector, otherwise use defaults
        default_cutter = st.session_state.cutter_diameter if st.session_state.cutter_diameter is not None else (1.0 if unit == "Inches" else 25.0)
        
        cutter_diameter = st.number_input(
            f"Cutter Diameter ({unit_label})",
            min_value=0.0,
            value=default_cutter,
            step=0.001 if unit == "Inches" else 0.1,
            format="%.3f",
            help="The diameter of the cutting tool"
        )
        
        st.markdown("""
            <style>
            @keyframes blink {
                50% { visibility: hidden; }
            }
            .blink-warning-box {
                color: red;
                font-weight: bold;
                font-size: 16px;
                animation: blink 2s step-end infinite;
                width: 100%;
                height: 50px;
                display: flex;
                align-items: center;
                justify-content: center;
                border: 2px solid red;
                border-radius: 4px;
                background-color: rgba(255, 0, 0, 0.05);
                box-sizing: border-box;
                margin-top: 8px;
                margin-bottom: 8px;
                padding: 8px;
                text-align: center;
            }
            </style>
            <div class="blink-warning-box">DOUBLE CHECK PILOT LENGTH</div>
        """, unsafe_allow_html=True)
    
    # Calculate button - centered and prominent
    submit_button = st.form_submit_button("🔧 Calculate Cutting Depth", use_container_width=True, type="primary")

# Close the input section container
st.markdown('</div>', unsafe_allow_html=True)

# Only show results when the Calculate button is clicked
if submit_button:
    # Validation
    errors = []
    if pipe_od <= pipe_id:
        errors.append("⚠️ Outside diameter must be greater than inside diameter")
    if pipe_id <= 0:
        errors.append("⚠️ Inside diameter must be greater than 0")
    if pipe_od <= 0:
        errors.append("⚠️ Outside diameter must be greater than 0")
    if cutter_diameter <= 0:
        errors.append("⚠️ Cutter diameter must be greater than 0")

    if errors:
        for error in errors:
            st.error(error)
    else:
        # Calculate wall thickness
        wall_thickness = (pipe_od - pipe_id) / 2
        
        # Calculate cutting depth
        # Hole saw with flat cutting edge (vertical line of height = cutter_diameter)
        # Moving horizontally from outside toward center on ONE side of the pipe
        cutter_radius = cutter_diameter / 2
        pipe_outer_radius = pipe_od / 2
        pipe_inner_radius = pipe_id / 2
        
        # Start position: CENTER of cutter aligns with outer diameter
        start_x = pipe_outer_radius
        
        # End position: TOP and BOTTOM edges of cutter touch inner diameter
        # For a vertical line at x with edges at y = ±cutter_radius
        # Circle equation: x² + y² = R_inner²
        # Edges touch when: x² + cutter_radius² = R_inner²
        
        if cutter_radius > pipe_inner_radius:
            # Cutter is too tall - edges won't fit inside inner circle
            end_x = 0
            cutting_depth = start_x - end_x
            warning_msg = "⚠️ Cutter diameter is larger than pipe inner diameter"
        else:
            # End position where edges touch inner circle
            end_x = np.sqrt(pipe_inner_radius**2 - cutter_radius**2)
            cutting_depth = start_x - end_x
            warning_msg = None
        
        # Results section
        st.header("Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Wall Thickness", f"{wall_thickness:.3f} {unit_label}")
        
        with col2:
            st.metric("Cutter Radius", f"{cutter_radius:.3f} {unit_label}")
        
        # Display cutting depth in both decimal and fraction
        st.subheader("Cutting Depth")
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.metric("Decimal", f"{cutting_depth:.3f} {unit_label}")
        
        with col_b:
            if unit == "Inches":
                fraction_str = to_fraction_sixteenths(cutting_depth)
                st.metric("Fraction (1/16\")", f"{fraction_str} {unit_label}")
            else:
                st.metric("Millimeters", f"{cutting_depth:.3f} {unit_label}")
        
        if warning_msg:
            st.markdown(f"""
                <style>
                @keyframes blink {{
                    50% {{ visibility: hidden; }}
                }}
                .cutter-warning-box {{
                    color: red;
                    font-weight: bold;
                    font-size: 24px;
                    animation: blink 2s step-end infinite;
                    width: 100%;
                    height: 80px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    border: 3px solid red;
                    border-radius: 4px;
                    background-color: rgba(255, 0, 0, 0.1);
                    box-sizing: border-box;
                    margin-top: 16px;
                    margin-bottom: 16px;
                    padding: 16px;
                    text-align: center;
                }}
                </style>
                <div class="cutter-warning-box">{warning_msg}</div>
            """, unsafe_allow_html=True)
        
        # Visualization
        st.header("Cross-Section View")
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Draw pipe cross-section
        outer_circle = plt.Circle((0, 0), pipe_od/2, color='#2E86AB', fill=False, linewidth=3, label='Outer Diameter')
        inner_circle = plt.Circle((0, 0), pipe_id/2, color='#A23B72', fill=False, linewidth=3, label='Inner Diameter')
        
        # Fill the wall
        theta = np.linspace(0, 2*np.pi, 100)
        outer_x = (pipe_od/2) * np.cos(theta)
        outer_y = (pipe_od/2) * np.sin(theta)
        inner_x = (pipe_id/2) * np.cos(theta)
        inner_y = (pipe_id/2) * np.sin(theta)
        
        ax.fill(outer_x, outer_y, color='#2E86AB', alpha=0.2)
        ax.fill(inner_x, inner_y, color='white', alpha=1)
        
        ax.add_patch(outer_circle)
        ax.add_patch(inner_circle)
        
        # Draw flat cutting edge at start position (first contact with OD)
        # Vertical line from -cutter_radius to +cutter_radius
        ax.plot([start_x, start_x], [-cutter_radius, cutter_radius], 
                'o--', color='#C73E1D', linewidth=4, markersize=8,
                label='Start Position', alpha=0.7)
        
        # Draw flat cutting edge at end position (clearing ID)
        ax.plot([end_x, end_x], [-cutter_radius, cutter_radius], 
                '-', color='#028858', linewidth=4, markersize=8,
                label='End Position', alpha=0.8)
        
        # Draw cutting depth line showing travel distance (at y=0)
        ax.plot([start_x, end_x], [0, 0], 'r-', linewidth=3, 
                label=f'Travel Distance: {cutting_depth:.3f} {unit_label}', alpha=0.6)
        ax.plot([start_x], [0], 'ro', markersize=10)
        ax.plot([end_x], [0], 'go', markersize=10)
        
        # Add dimension lines
        ax.annotate('', xy=(pipe_od/2, -pipe_od/2 - 0.3), xytext=(-pipe_od/2, -pipe_od/2 - 0.3),
                    arrowprops=dict(arrowstyle='<->', color='black', lw=1.5))
        ax.text(0, -pipe_od/2 - 0.5, f'OD: {pipe_od:.3f} {unit_label}', 
                ha='center', va='top', fontsize=10, weight='bold')
        
        # Adjust view limits to show both cutter positions
        max_extent = max(pipe_od, start_x + cutter_radius)
        ax.set_xlim(-max_extent * 0.6, max_extent * 1.1)
        ax.set_ylim(-max_extent * 0.8, max_extent * 0.8)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right', fontsize=10)
        ax.set_xlabel(f'Distance ({unit_label})', fontsize=11)
        ax.set_ylabel(f'Distance ({unit_label})', fontsize=11)
        ax.set_title('Pipe Cross-Section with Cutter Position', fontsize=14, weight='bold')
        
        st.pyplot(fig)
        
        # Formula explanation
        with st.expander("📐 Calculation Method"):
            st.markdown(f"""
            **Given:**
            - Pipe Inside Diameter (ID) = {pipe_id:.3f} {unit_label}
            - Pipe Outside Diameter (OD) = {pipe_od:.3f} {unit_label}
            - Cutter Diameter = {cutter_diameter:.3f} {unit_label}
            
            **Calculations:**
            1. Wall Thickness = (OD - ID) / 2 = ({pipe_od:.3f} - {pipe_id:.3f}) / 2 = **{wall_thickness:.3f} {unit_label}**
            
            2. Pipe Outer Radius = {pipe_od:.3f} / 2 = {pipe_outer_radius:.3f} {unit_label}
            
            3. Pipe Inner Radius = {pipe_id:.3f} / 2 = {pipe_inner_radius:.3f} {unit_label}
            
            4. Cutter Radius = {cutter_diameter:.3f} / 2 = {cutter_radius:.3f} {unit_label}
            
            5. Start Position (center aligns with OD):
               - x_start = R_outer = {pipe_outer_radius:.3f} {unit_label}
            
            6. End Position (edges touch ID):
               - x_end = √(R_inner² - cutter_radius²)
               - x_end = √({pipe_inner_radius:.3f}² - {cutter_radius:.3f}²) = **{end_x:.3f} {unit_label}**
            
            7. **Cutting Depth = x_start - x_end = {start_x:.3f} - {end_x:.3f} = {cutting_depth:.3f} {unit_label}**
            
            **Explanation:**
            This calculation is for a hole saw with a flat cutting edge (vertical line) of height equal to the cutter diameter. 
            Starting position: the CENTER of the cutter aligns with the outer diameter. End position: the TOP and BOTTOM edges 
            of the cutter touch the inner diameter on the same side. The cutting depth is the horizontal distance traveled 
            between these two positions.
        """)

# Footer
st.markdown("---")
st.markdown("**Note:** This calculator provides theoretical cutting depth based on geometric calculations. Always verify with actual cutting specifications and safety requirements.")
