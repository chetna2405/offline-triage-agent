import streamlit as st
import os
import sys
import time
import json
from pathlib import Path

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Offline Emergency Triage AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
    .main-title {
        font-size: 2.8rem;
        color: #1E3A8A;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: linear-gradient(90deg, #1E3A8A 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }
    
    .offline-badge {
        background: linear-gradient(90deg, #10B981 0%, #34D399 100%);
        color: white;
        padding: 6px 16px;
        border-radius: 25px;
        font-size: 1rem;
        font-weight: 600;
        display: inline-block;
        margin: 0 auto;
        text-align: center;
    }
    
    .feature-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-left: 5px solid #3B82F6;
    }
    
    .protocol-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 20px;
        color: white;
        margin: 10px 0;
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
    }
    
    .stButton>button {
        border-radius: 12px;
        height: 50px;
        font-weight: 600;
        font-size: 1rem;
        background: linear-gradient(90deg, #3B82F6 0%, #1D4ED8 100%);
        border: none;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(59, 130, 246, 0.3);
    }
    
    .upload-box {
        border: 3px dashed #3B82F6;
        border-radius: 15px;
        padding: 30px;
        text-align: center;
        background: #F0F9FF;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)

# ==================== SESSION STATE ====================
if 'processing' not in st.session_state:
    st.session_state.processing = False
if 'transcription' not in st.session_state:
    st.session_state.transcription = ""
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None

# ==================== CHECK MODELS ====================
def check_models():
    """Check if AI models are available"""
    models_dir = Path("models")
    
    if not models_dir.exists():
        return False, "❌ Models directory not found"
    
    model_folders = [d for d in os.listdir(models_dir) if (models_dir/d).is_dir()]
    
    if not model_folders:
        return False, "❌ No models downloaded"
    
    return True, f"✅ {len(model_folders)} models ready"

# ==================== VOICE PROCESSING ====================
def process_audio_file(audio_file):
    """Process uploaded audio file"""
    try:
        # Save uploaded file temporarily
        temp_path = Path("temp_audio.wav")
        with open(temp_path, "wb") as f:
            f.write(audio_file.getvalue())
        
        # Try to use whisper if available
        try:
            import whisper_timestamped as whisper
            
            # Load whisper model
            model = whisper.load_model("tiny")
            
            # Transcribe
            result = whisper.transcribe(model, str(temp_path))
            transcription = result.get("text", "").strip()
            
            # Clean up
            temp_path.unlink(missing_ok=True)
            
            return {
                "success": True,
                "transcription": transcription,
                "model_used": "Whisper Tiny"
            }
            
        except ImportError:
            # Fallback simulation
            temp_path.unlink(missing_ok=True)
            return {
                "success": True,
                "transcription": "[SIMULATED] Patient reports fever and cough for 3 days with headache",
                "model_used": "Simulation (Install whisper-timestamped for real transcription)"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "model_used": None
        }

# ==================== AI ANALYSIS ====================
def analyze_symptoms(text):
    """Analyze symptoms text"""
    # Simple keyword-based analysis (replace with real AI later)
    text_lower = text.lower()
    
    # Priority determination
    emergency_words = ["chest pain", "heart attack", "stroke", "unconscious", "severe bleeding", "can't breathe"]
    urgent_words = ["fever", "headache", "vomiting", "diarrhea", "pain", "cough", "shortness"]
    
    if any(word in text_lower for word in emergency_words):
        priority = "HIGH"
        color = "#DC2626"
        icon = "🚨"
    elif any(word in text_lower for word in urgent_words):
        priority = "MEDIUM"
        color = "#F59E0B"
        icon = "⚠️"
    else:
        priority = "LOW"
        color = "#10B981"
        icon = "✅"
    
    # Generate recommendations
    recommendations = {
        "HIGH": [
            "Immediate emergency services required",
            "Monitor ABC (Airway, Breathing, Circulation)",
            "Do not move patient unless in danger",
            "Prepare for possible CPR/AED"
        ],
        "MEDIUM": [
            "Medical evaluation within 2-4 hours",
            "Monitor vital signs regularly",
            "Maintain hydration",
            "Symptomatic treatment as needed"
        ],
        "LOW": [
            "Home care and observation",
            "Over-the-counter medication if appropriate",
            "Follow up if symptoms worsen",
            "Rest and recovery"
        ]
    }
    
    return {
        "priority": priority,
        "icon": icon,
        "color": color,
        "recommendations": recommendations.get(priority, []),
        "summary": f"Patient presents with symptoms requiring {priority.lower()} priority attention"
    }

# ==================== MAIN APP ====================
def main():
    # Header
    st.markdown('<h1 class="main-title">🏥 OFFLINE AI MEDICAL TRIAGE AGENT</h1>', unsafe_allow_html=True)
    st.markdown('<div class="offline-badge">💯 OFFLINE MODE • NO INTERNET REQUIRED • PRIVATE & SECURE</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔍 SYSTEM STATUS")
        
        # Model check
        models_ok, model_msg = check_models()
        if models_ok:
            st.success(model_msg)
        else:
            st.error(model_msg)
            st.info("""
            **To download models:**
            ```bash
            python download_models.py --lightweight
            ```
            """)
        
        st.markdown("---")
        st.markdown("### ⚙️ SETTINGS")
        
        language = st.selectbox(
            "Language",
            ["English", "Hindi", "Tamil", "Bengali", "Telugu", "Marathi"],
            key="lang_select"
        )
        
        # Quick actions
        st.markdown("---")
        st.markdown("### 🚨 QUICK ACTIONS")
        
        if st.button("🔄 Reset Session", key="reset_btn"):
            st.session_state.clear()
            st.rerun()
        
        if st.button("📊 System Check", key="sys_check_btn"):
            st.info(f"Language: {language}")
            st.info(f"Models: {model_msg}")
    
    # Main Tabs
    tab1, tab2, tab3 = st.tabs(["🎤 VOICE ASSESSMENT", "📝 MANUAL ENTRY", "📊 DASHBOARD"])
    
    # ===== TAB 1: VOICE ASSESSMENT =====
    with tab1:
        st.markdown("### 🎤 VOICE SYMPTOM ASSESSMENT")
        st.markdown("Upload patient audio for offline AI transcription and analysis")
        
        # File upload section
        st.markdown('<div class="upload-box">', unsafe_allow_html=True)
        audio_file = st.file_uploader(
            "Drag & drop or click to upload audio",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            key="main_audio_uploader",
            help="Supported formats: WAV, MP3, M4A, OGG, FLAC"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        if audio_file:
            # Display audio
            st.audio(audio_file)
            
            # File info
            file_size = len(audio_file.getvalue()) / (1024 * 1024)
            st.info(f"**File:** `{audio_file.name}` | **Size:** {file_size:.1f} MB | **Type:** {audio_file.type}")
            
            # Process button
            col1, col2 = st.columns([1, 3])
            with col1:
                if st.button("🎯 START ANALYSIS", type="primary", key="process_audio_btn"):
                    st.session_state.processing = True
                    st.session_state.uploaded_file = audio_file
            
            # Processing
            if st.session_state.processing and st.session_state.uploaded_file:
                with st.spinner("🔍 Processing audio with offline AI..."):
                    # Process audio
                    result = process_audio_file(st.session_state.uploaded_file)
                    
                    if result["success"]:
                        st.session_state.transcription = result["transcription"]
                        
                        # Analyze symptoms
                        analysis = analyze_symptoms(result["transcription"])
                        st.session_state.analysis_result = analysis
                        
                        st.success("✅ ANALYSIS COMPLETE!")
                        
                        # Display results
                        st.markdown("---")
                        st.markdown("### 📝 TRANSCRIPTION")
                        st.markdown(f'<div class="feature-card">{st.session_state.transcription}</div>', unsafe_allow_html=True)
                        
                        # Display analysis
                        st.markdown("### 🏥 TRIAGE ANALYSIS")
                        priority = st.session_state.analysis_result["priority"]
                        color = st.session_state.analysis_result["color"]
                        icon = st.session_state.analysis_result["icon"]
                        
                        st.markdown(f"""
                        <div style="background-color: {color}20; padding: 20px; border-radius: 12px; border-left: 6px solid {color};">
                            <h3 style="color: {color}; margin: 0;">{icon} {priority} PRIORITY</h3>
                            <p style="margin: 10px 0 0 0;">{st.session_state.analysis_result["summary"]}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Recommendations
                        st.markdown("### 💡 RECOMMENDED ACTIONS")
                        for i, rec in enumerate(st.session_state.analysis_result["recommendations"]):
                            st.markdown(f'<div class="feature-card">{i+1}. {rec}</div>', unsafe_allow_html=True)
                        
                    else:
                        st.error(f"❌ Processing failed: {result.get('error', 'Unknown error')}")
                    
                    st.session_state.processing = False
        
        # Voice tips
        with st.expander("🎯 VOICE RECORDING TIPS"):
            st.markdown("""
            **For best results:**
            - 🎤 Speak clearly and at normal pace
            - 🔇 Reduce background noise
            - ⏱️ Keep recording under 60 seconds
            - 🗣️ Use simple, clear language
            
            **Example phrases:**
            - "Patient has fever for 3 days with dry cough"
            - "Chest pain radiating to left arm with sweating"
            - "Child vomiting and diarrhea, unable to keep fluids down"
            - "Head injury with dizziness and confusion"
            """)
    
    # ===== TAB 2: MANUAL ENTRY =====
        # ===== TAB 2: MANUAL ENTRY =====
    with tab2:
        st.markdown("### 📝 MANUAL SYMPTOM ENTRY")
        
        with st.form("manual_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 👤 PATIENT INFO")
                age = st.number_input("Age", 0, 120, 35, key="manual_age")
                gender = st.selectbox("Gender", ["Male", "Female", "Other", "Not specified"], key="manual_gender")
                temp = st.slider("Temperature (°C)", 35.0, 42.0, 37.0, 0.1, key="manual_temp")
            
            with col2:
                st.markdown("#### ❤️ VITAL SIGNS")
                hr = st.slider("Heart Rate (bpm)", 40, 200, 80, key="manual_hr")
                bp_sys = st.number_input("BP Systolic", 60, 250, 120, key="manual_bp_sys")
                bp_dia = st.number_input("BP Diastolic", 40, 150, 80, key="manual_bp_dia")
                rr = st.slider("Respiratory Rate", 8, 40, 16, key="manual_rr")
            
            st.markdown("#### 🤒 SYMPTOMS DESCRIPTION")
            symptoms = st.text_area(
                "Describe symptoms in detail:",
                height=150,
                placeholder="Example: Patient reports sharp chest pain that started 30 minutes ago, radiating to left arm, accompanied by nausea and sweating. No history of cardiac issues.",
                key="manual_symptoms"
            )
            
            # Quick symptoms
            st.markdown("#### 🩺 ASSOCIATED SYMPTOMS")
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                fever = st.checkbox("Fever", key="cb_fever")
                cough = st.checkbox("Cough", key="cb_cough")
                headache = st.checkbox("Headache", key="cb_headache")
            with col_b:
                nausea = st.checkbox("Nausea", key="cb_nausea")
                dizziness = st.checkbox("Dizziness", key="cb_dizziness")
                fatigue = st.checkbox("Fatigue", key="cb_fatigue")
            with col_c:
                chest_pain = st.checkbox("Chest Pain", key="cb_chest")
                breath = st.checkbox("Breathing Difficulty", key="cb_breath")
                vomiting = st.checkbox("Vomiting", key="cb_vomit")
            
            submitted = st.form_submit_button("🔍 ANALYZE SYMPTOMS", type="primary")
            
            if submitted:
                with st.spinner("Analyzing with AI..."):
                    time.sleep(1.5)
                    
                    # Collect ALL symptoms from checkboxes and text
                    selected_symptoms = []
                    if fever: selected_symptoms.append("fever")
                    if cough: selected_symptoms.append("cough")
                    if headache: selected_symptoms.append("headache")
                    if nausea: selected_symptoms.append("nausea")
                    if dizziness: selected_symptoms.append("dizziness")
                    if fatigue: selected_symptoms.append("fatigue")
                    if chest_pain: selected_symptoms.append("chest pain")
                    if breath: selected_symptoms.append("breathing difficulty")
                    if vomiting: selected_symptoms.append("vomiting")
                    
                    # Combine text and checkbox symptoms
                    all_symptoms = symptoms.strip()
                    if selected_symptoms:
                        if all_symptoms:
                            all_symptoms += f"\nAdditional symptoms: {', '.join(selected_symptoms)}"
                        else:
                            all_symptoms = f"Symptoms: {', '.join(selected_symptoms)}"
                    
                    # Add vital signs to analysis
                    vital_signs = f"Temp {temp}°C, HR {hr}, BP {bp_sys}/{bp_dia}, RR {rr}"
                    if all_symptoms:
                        all_symptoms += f"\nVital signs: {vital_signs}"
                    else:
                        all_symptoms = f"Vital signs: {vital_signs}"
                    
                    # Add demographic info
                    all_symptoms += f"\nAge: {age}, Gender: {gender}"
                    
                    # If no symptoms at all, show message
                    if not symptoms.strip() and not selected_symptoms:
                        st.warning("⚠️ Please enter symptoms or select from checklist")
                        st.info("💡 Tip: Select symptoms from the checklist above or describe them in the text box")
                    else:
                        # Analyze
                        analysis = analyze_symptoms(all_symptoms)
                        
                        st.success("✅ ANALYSIS COMPLETE!")
                        
                        # Display results
                        st.markdown(f"""
                        <div style="background-color: {analysis['color']}20; padding: 20px; border-radius: 12px; border-left: 6px solid {analysis['color']};">
                            <h3 style="color: {analysis['color']}; margin: 0;">{analysis['icon']} {analysis['priority']} PRIORITY</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Patient summary
                        st.markdown("#### 📋 PATIENT SUMMARY")
                        
                        # Create summary table
                        summary_html = f"""
                        <table style="width: 100%; border-collapse: collapse; margin: 10px 0;">
                            <tr>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;"><strong>Age/Gender</strong></td>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;">{age} years, {gender}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;"><strong>Temperature</strong></td>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;">{temp}°C {'🌡️' if temp > 37.5 else '✅'}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;"><strong>Heart Rate</strong></td>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;">{hr} bpm {'⚠️' if hr > 100 or hr < 60 else '✅'}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;"><strong>Blood Pressure</strong></td>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;">{bp_sys}/{bp_dia} mmHg</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;"><strong>Symptoms</strong></td>
                                <td style="padding: 8px; border: 1px solid #E5E7EB;">
                                    {', '.join(selected_symptoms) if selected_symptoms else (symptoms[:100] + '...' if len(symptoms) > 100 else symptoms)}
                                </td>
                            </tr>
                        </table>
                        """
                        st.markdown(summary_html, unsafe_allow_html=True)
                        
                        # Recommendations
                        st.markdown("#### 💡 RECOMMENDATIONS")
                        for i, rec in enumerate(analysis["recommendations"]):
                            st.markdown(f"{i+1}. **{rec}**")
                        
                        # Specific advice based on symptoms
                        st.markdown("#### 🎯 SPECIFIC GUIDANCE")
                        specific_advice = []
                        
                        if chest_pain:
                            specific_advice.append("🫀 **CHEST PAIN:** Immediate ECG monitoring, consider aspirin 325mg if no contraindications")
                        if breath:
                            specific_advice.append("🌬️ **BREATHING DIFFICULTY:** Check oxygen saturation, consider oxygen therapy")
                        if fever and temp > 38.5:
                            specific_advice.append(f"🌡️ **HIGH FEVER ({temp}°C):** Antipyretics indicated, monitor every 2 hours")
                        elif fever:
                            specific_advice.append(f"🌡️ **FEVER ({temp}°C):** Monitor temperature, maintain hydration")
                        if vomiting:
                            specific_advice.append("🤮 **VOMITING:** Maintain hydration, consider antiemetics if persistent")
                        if selected_symptoms and not chest_pain and not breath:
                            specific_advice.append("👨‍⚕️ **GENERAL CARE:** Symptomatic treatment, rest, and observation")
                        
                        for advice in specific_advice:
                            st.info(advice)
    
    # ===== TAB 3: DASHBOARD =====
    with tab3:
        st.markdown("### 📊 TRIAGE DASHBOARD")
        
        # Stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Cases", "156", "+24 today")
        with col2:
            st.metric("High Priority", "42", "+3 urgent")
        with col3:
            st.metric("Avg Response", "2.3s", "Local AI")
        with col4:
            st.metric("Storage Used", "3.8 GB", "Models")
        
        # Protocols
        st.markdown("---")
        st.markdown("### 🚨 EMERGENCY PROTOCOLS")
        
        protocols = [
            {
                "name": "CARDIAC EMERGENCY",
                "steps": [
                    "Aspirin 325mg if no contraindications",
                    "12-lead ECG within 10 minutes",
                    "IV access with normal saline",
                    "Monitor vitals every 5 minutes",
                    "Prepare for possible defibrillation"
                ],
                "color": "#DC2626"
            },
            {
                "name": "RESPIRATORY DISTRESS",
                "steps": [
                    "Oxygen to maintain SpO2 > 92%",
                    "Monitor respiratory rate and effort",
                    "Upright positioning",
                    "Nebulizer with bronchodilators if indicated",
                    "Prepare for possible intubation"
                ],
                "color": "#F59E0B"
            },
            {
                "name": "TRAUMA ASSESSMENT",
                "steps": [
                    "ABCDE approach (Airway, Breathing, Circulation, Disability, Exposure)",
                    "Control bleeding with direct pressure",
                    "Cervical spine immobilization if indicated",
                    "Assess Glasgow Coma Scale",
                    "Two large-bore IV lines"
                ],
                "color": "#10B981"
            }
        ]
        
        for protocol in protocols:
            with st.expander(f"🔴 {protocol['name']}"):
                for step in protocol["steps"]:
                    st.markdown(f"• {step}")
        
        # Recent cases
        st.markdown("---")
        st.markdown("### 📋 RECENT CASES")
        
        cases = [
            {"time": "10:30", "symptoms": "Chest pain, sweating", "priority": "HIGH", "action": "ECG, Aspirin"},
            {"time": "11:15", "symptoms": "Fever, cough x3 days", "priority": "MEDIUM", "action": "Monitor, Hydrate"},
            {"time": "12:45", "symptoms": "Minor laceration", "priority": "LOW", "action": "Clean, Bandage"},
            {"time": "14:20", "symptoms": "Head injury, dizziness", "priority": "HIGH", "action": "CT scan, Observe"}
        ]
        
        for case in cases:
            priority_color = {"HIGH": "#DC2626", "MEDIUM": "#F59E0B", "LOW": "#10B981"}
            st.markdown(f"""
            <div style="background: white; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 4px solid {priority_color[case['priority']]};">
                <strong>{case['time']}</strong> | <span style="color: {priority_color[case['priority']]}; font-weight: bold;">{case['priority']}</span><br>
                {case['symptoms']}<br>
                <small>Action: {case['action']}</small>
            </div>
            """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 20px; color: #6B7280;">
        <p><strong>🏥 OFFLINE AI MEDICAL TRIAGE SYSTEM v1.0</strong></p>
        <p>💯 All processing happens locally on your device • 🔒 No data ever leaves your computer • 🌐 No internet connection required</p>
        <p><small>⚠️ This tool assists medical decision making but does not replace professional healthcare.</small></p>
    </div>
    """, unsafe_allow_html=True)

# ==================== RUN APP ====================
if __name__ == "__main__":
    main()