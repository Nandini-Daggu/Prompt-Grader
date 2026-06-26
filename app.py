"""
Prompt Doctor — Main Streamlit Application
Two-panel layout: prompt editor + level info on the left, verdict + live output on the right.
"""

import streamlit as st
import json
import time
from levels import LEVELS, get_level
from runner import run_prompt
from examiner import grade_prompt, DOMAINS

# ─── Page Configuration ───────────────────────────────────────────────────────

st.set_page_config(
    page_title="Prompt Doctor",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── Custom CSS — 3D Pastel Theme ──────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ─── Global Reset & Base ──────────────────────────────────────────── */
    html, body, [class*="st-"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp {
        background: #F0ECFA;
        background-image:
            radial-gradient(ellipse at 10% 8%, rgba(255, 182, 193, 0.18) 0%, transparent 55%),
            radial-gradient(ellipse at 90% 88%, rgba(181, 234, 215, 0.15) 0%, transparent 55%),
            radial-gradient(ellipse at 50% 50%, rgba(200, 180, 255, 0.10) 0%, transparent 60%);
    }
    .stApp > header { display: none; }
    .main > .block-container {
        padding: 1.2rem 1.8rem 1.8rem;
        max-width: 1440px;
    }

    /* ─── 3D Depth Layer ────────────────────────────────────────────────── */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background:
            radial-gradient(ellipse 800px 600px at 20% 30%, rgba(255,255,255,0.04) 0%, transparent 70%),
            radial-gradient(ellipse 600px 400px at 80% 60%, rgba(255,255,255,0.03) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
    }

    /* ─── Scrollbar ────────────────────────────────────────────────────── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(180, 160, 220, 0.3); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(180, 160, 220, 0.5); }

    /* ─── Typography ───────────────────────────────────────────────────── */
    .main-header {
        font-size: 1.8rem;
        font-weight: 800;
        color: #3D2E5C;
        margin-bottom: 0.05rem;
        letter-spacing: -0.025em;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        text-shadow: 0 2px 4px rgba(160, 140, 200, 0.15);
    }
    .main-header span.gradient {
        background: linear-gradient(135deg, #9B7FD4, #F472B6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        filter: drop-shadow(0 2px 8px rgba(167, 139, 250, 0.2));
    }
    .sub-header {
        font-size: 0.85rem;
        color: rgba(74, 63, 107, 0.5);
        margin-bottom: 0.9rem;
        font-weight: 400;
        letter-spacing: -0.01em;
    }

    /* ─── Global Headers ───────────────────────────────────────────────── */
    h1, h2, h3, h4, h5, h6 {
        color: #3D2E5C !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
    }
    h3 {
        font-size: 1rem !important;
        margin-bottom: 0.65rem !important;
    }
    .stMarkdown p, .stMarkdown li, .stMarkdown span:not([class]) {
        color: #5D5278;
        font-size: 0.87rem;
        line-height: 1.65;
    }
    .stMarkdown strong { color: #3D2E5C; }

    /* ─── 3D Level Progress Segments ──────────────────────────────────────── */
    div[data-testid="column"] {
        padding: 0 0.2rem !important;
        transition: padding 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .stButton > button[kind="secondary"],
    .stButton > button[kind="primary"],
    .stButton > button:disabled {
        width: 100%;
        border: none;
        border-radius: 14px !important;
        padding: 0.45rem 0.2rem !important;
        font-size: 0.78rem !important;
        font-weight: 700 !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        letter-spacing: 0.01em;
        position: relative;
        overflow: visible;
    }
    .stButton > button[kind="secondary"] {
        background: linear-gradient(145deg, #d4f5e0, #b8edd0) !important;
        color: #3D7A64 !important;
        box-shadow:
            0 4px 10px rgba(167, 243, 208, 0.25),
            inset 0 1px 0 rgba(255,255,255,0.7),
            inset 0 -1px 0 rgba(0,0,0,0.05) !important;
        transform: perspective(600px) translateZ(0);
    }
    .stButton > button[kind="secondary"]:hover {
        transform: perspective(600px) translateZ(4px) translateY(-1px);
        box-shadow:
            0 8px 20px rgba(167, 243, 208, 0.3),
            inset 0 1px 0 rgba(255,255,255,0.8),
            inset 0 -1px 0 rgba(0,0,0,0.05) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(145deg, #e0d8ff, #cdc2f5) !important;
        color: #5A3F8A !important;
        box-shadow:
            0 6px 14px rgba(167, 139, 250, 0.2),
            0 2px 4px rgba(167, 139, 250, 0.1),
            inset 0 1px 0 rgba(255,255,255,0.8),
            inset 0 -1px 0 rgba(0,0,0,0.05) !important;
        transform: perspective(600px) translateZ(0);
    }
    .stButton > button[kind="primary"]:hover {
        transform: perspective(600px) translateZ(6px) translateY(-1px);
        box-shadow:
            0 10px 24px rgba(167, 139, 250, 0.25),
            0 3px 6px rgba(167, 139, 250, 0.12),
            inset 0 1px 0 rgba(255,255,255,0.9),
            inset 0 -1px 0 rgba(0,0,0,0.05) !important;
    }
    .stButton > button:disabled {
        background: linear-gradient(145deg, #ece8f5, #e4def0) !important;
        color: rgba(74, 63, 107, 0.3) !important;
        cursor: not-allowed;
        opacity: 0.6;
        box-shadow:
            0 2px 4px rgba(160, 140, 200, 0.08),
            inset 0 1px 0 rgba(255,255,255,0.5) !important;
        transform: none;
    }
    .stButton > button:disabled:hover {
        transform: none !important;
        box-shadow: 0 2px 4px rgba(160, 140, 200, 0.08) !important;
    }
    .stButton > button > div {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.3rem;
    }

    /* ─── 3D Level Card ───────────────────────────────────────────────────── */
    .level-card {
        background: rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 18px;
        padding: 1.25rem 1.25rem 0.75rem;
        margin-bottom: 1.25rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow:
            0 8px 32px rgba(160, 140, 200, 0.10),
            0 2px 8px rgba(160, 140, 200, 0.06),
            inset 0 1px 0 rgba(255,255,255,0.8),
            inset 0 -1px 0 rgba(0,0,0,0.03);
        transform: perspective(800px) rotateX(0.5deg) translateZ(0);
    }
    .level-card:hover {
        border-color: rgba(200, 180, 230, 0.3);
        box-shadow:
            0 16px 48px rgba(160, 140, 200, 0.14),
            0 4px 12px rgba(160, 140, 200, 0.08),
            inset 0 1px 0 rgba(255,255,255,0.9),
            inset 0 -1px 0 rgba(0,0,0,0.03);
        transform: perspective(800px) rotateX(0deg) translateZ(4px);
    }
    .level-card.passed {
        border-color: rgba(167, 243, 208, 0.4);
        background: rgba(236, 253, 245, 0.75);
        box-shadow:
            0 8px 32px rgba(167, 243, 208, 0.12),
            0 2px 8px rgba(167, 243, 208, 0.06),
            inset 0 1px 0 rgba(255,255,255,0.8);
    }
    .level-card.active {
        border-color: rgba(199, 210, 254, 0.5);
        background: rgba(238, 242, 255, 0.75);
        box-shadow:
            0 8px 32px rgba(167, 139, 250, 0.12),
            0 2px 8px rgba(167, 139, 250, 0.06),
            inset 0 1px 0 rgba(255,255,255,0.8);
    }
    .level-card.locked {
        opacity: 0.45;
        border-color: rgba(200, 190, 220, 0.15);
        background: rgba(240, 235, 250, 0.4);
        transform: none;
    }
    .level-card h3 {
        font-size: 1rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
        color: #3D2E5C !important;
    }
    .level-card p {
        font-size: 0.82rem !important;
        color: #6D6290 !important;
        line-height: 1.6 !important;
    }

    /* ─── Principles List in Card ───────────────────────────────────────── */
    .level-card .stMarkdown p { font-size: 0.82rem !important; }
    .level-card strong { color: #3D2E5C !important; }
    .level-card .stCaption { color: rgba(74, 63, 107, 0.4) !important; font-size: 0.78rem !important; }

    /* ─── 3D Principle Pass / Fail ─────────────────────────────────────────── */
    .principle-pass {
        color: #3D8A6F !important;
        font-weight: 700;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.3rem 0;
        text-shadow: 0 1px 0 rgba(255,255,255,0.5);
    }
    .principle-fail {
        color: #D46A6A !important;
        font-weight: 700;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.3rem 0;
        text-shadow: 0 1px 0 rgba(255,255,255,0.5);
    }

    /* ─── 3D Weakness Box ──────────────────────────────────────────────────── */
    .weakness-box {
        background: linear-gradient(145deg, rgba(254, 215, 170, 0.2), rgba(254, 215, 170, 0.1));
        border: 1px solid rgba(254, 215, 170, 0.35);
        border-radius: 14px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.83rem;
        color: #6B4D3A;
        line-height: 1.5;
        box-shadow:
            0 2px 8px rgba(254, 215, 170, 0.08),
            inset 0 1px 0 rgba(255,255,255,0.5);
    }
    .weakness-box strong { color: #D68D5C; }

    /* ─── 3D Question Box ──────────────────────────────────────────────────── */
    .question-box {
        background: linear-gradient(145deg, rgba(199, 210, 254, 0.2), rgba(199, 210, 254, 0.1));
        border: 1px solid rgba(199, 210, 254, 0.35);
        border-radius: 14px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        font-size: 0.83rem;
        color: #4A4E7A;
        line-height: 1.5;
        box-shadow:
            0 2px 8px rgba(199, 210, 254, 0.08),
            inset 0 1px 0 rgba(255,255,255,0.5);
    }
    .question-box strong { color: #7C7FBF; }

    /* ─── 3D Output Box ────────────────────────────────────────────────────── */
    .output-box {
        background: linear-gradient(145deg, #ede8f5, #e8e2f2);
        color: #3D2E5C;
        border-radius: 14px;
        padding: 1.25rem;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        font-size: 0.82rem;
        white-space: pre-wrap;
        max-height: 420px;
        overflow-y: auto;
        border: 1px solid rgba(200, 180, 230, 0.15);
        box-shadow:
            inset 0 2px 8px rgba(160, 140, 200, 0.08),
            0 4px 16px rgba(160, 140, 200, 0.06);
        line-height: 1.6;
    }

    /* ─── 3D TextArea ──────────────────────────────────────────────────────── */
    .stTextArea textarea {
        font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
        font-size: 0.85rem !important;
        background: linear-gradient(145deg, #ede8f5, #e8e2f2) !important;
        color: #3D2E5C !important;
        border: 1px solid rgba(200, 180, 230, 0.15) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        line-height: 1.6 !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow:
            inset 0 2px 8px rgba(160, 140, 200, 0.08),
            0 2px 4px rgba(160, 140, 200, 0.04) !important;
        caret-color: #A78BFA;
    }
    .stTextArea textarea:focus {
        border-color: rgba(167, 139, 250, 0.3) !important;
        box-shadow: inset 0 2px 8px rgba(160, 140, 200, 0.08), 0 0 0 3px rgba(167, 139, 250, 0.12) !important;
        outline: none !important;
    }
    .stTextArea textarea::placeholder {
        color: rgba(74, 63, 107, 0.25) !important;
    }

    /* ─── 3D Verdict Pass / Revise ─────────────────────────────────────────── */
    .verdict-pass {
        background: linear-gradient(145deg, rgba(167, 243, 208, 0.35), rgba(167, 243, 208, 0.15));
        color: #3D8A6F;
        padding: 0.9rem 1.25rem;
        border-radius: 14px;
        font-weight: 700;
        text-align: center;
        font-size: 1.05rem;
        border: 1px solid rgba(167, 243, 208, 0.4);
        box-shadow:
            0 4px 16px rgba(167, 243, 208, 0.12),
            inset 0 1px 0 rgba(255,255,255,0.6);
        letter-spacing: -0.01em;
        animation: fadeSlideUp 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        transform: perspective(600px) translateZ(0);
    }
    .verdict-revise {
        background: linear-gradient(145deg, rgba(254, 202, 202, 0.35), rgba(254, 202, 202, 0.15));
        color: #B85C5C;
        padding: 0.9rem 1.25rem;
        border-radius: 14px;
        font-weight: 700;
        text-align: center;
        font-size: 1.05rem;
        border: 1px solid rgba(254, 202, 202, 0.4);
        box-shadow:
            0 4px 16px rgba(254, 202, 202, 0.12),
            inset 0 1px 0 rgba(255,255,255,0.6);
        letter-spacing: -0.01em;
        animation: fadeSlideUp 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        transform: perspective(600px) translateZ(0);
    }

    /* ─── 3D Submit Button ─────────────────────────────────────────────────── */
    .stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(145deg, #A78BFA, #D472B5) !important;
        border: none !important;
        color: white !important;
        font-weight: 700 !important;
        padding: 0.65rem 1.5rem !important;
        border-radius: 14px !important;
        font-size: 0.9rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow:
            0 8px 20px rgba(167, 139, 250, 0.25),
            0 3px 6px rgba(167, 139, 250, 0.1),
            inset 0 1px 0 rgba(255,255,255,0.25) !important;
        letter-spacing: 0.01em;
        position: relative;
        overflow: hidden;
        transform: perspective(600px) translateZ(0);
        text-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    .stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled) {
        transform: perspective(600px) translateZ(8px) translateY(-2px);
        box-shadow:
            0 12px 32px rgba(167, 139, 250, 0.35),
            0 4px 8px rgba(167, 139, 250, 0.15),
            inset 0 1px 0 rgba(255,255,255,0.3) !important;
    }
    .stButton > button[data-testid="baseButton-primary"]:active:not(:disabled) {
        transform: perspective(600px) translateZ(-2px) translateY(0);
        box-shadow:
            0 2px 8px rgba(167, 139, 250, 0.2),
            inset 0 1px 0 rgba(255,255,255,0.1) !important;
    }
    .stButton > button[data-testid="baseButton-primary"]:disabled {
        background: linear-gradient(145deg, #d5d0e0, #ccc6d8) !important;
        color: rgba(74, 63, 107, 0.3) !important;
        box-shadow: 0 2px 4px rgba(160, 140, 200, 0.06) !important;
        cursor: not-allowed;
        transform: none;
    }
    .stButton > button[data-testid="baseButton-primary"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
        transition: left 0.6s ease;
    }
    .stButton > button[data-testid="baseButton-primary"]:hover::before { left: 100%; }

    /* ─── 3D Select / Dropdown ─────────────────────────────────────────────── */
    div[data-baseweb="select"] > div {
        background: rgba(255, 255, 255, 0.7) !important;
        border: 1px solid rgba(200, 180, 230, 0.15) !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
        box-shadow:
            0 2px 6px rgba(160, 140, 200, 0.06),
            inset 0 1px 0 rgba(255,255,255,0.6) !important;
    }
    div[data-baseweb="select"] > div:hover {
        border-color: rgba(200, 180, 230, 0.3) !important;
    }
    div[data-baseweb="select"] > div:focus-within {
        border-color: rgba(167, 139, 250, 0.35) !important;
        box-shadow: 0 0 0 3px rgba(167, 139, 250, 0.12) !important;
    }
    .stSelectbox label { color: rgba(74, 63, 107, 0.5) !important; font-size: 0.8rem !important; }
    div[data-baseweb="select"] span { color: #3D2E5C !important; font-size: 0.85rem !important; }

    /* ─── 3D Expander ──────────────────────────────────────────────────────── */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.55) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(200, 180, 230, 0.12) !important;
        font-size: 0.85rem !important;
        color: #5D5278 !important;
        transition: all 0.3s ease !important;
        padding: 0.5rem 1rem !important;
        box-shadow:
            0 2px 4px rgba(160, 140, 200, 0.04),
            inset 0 1px 0 rgba(255,255,255,0.5) !important;
    }
    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.75) !important;
        border-color: rgba(200, 180, 230, 0.25) !important;
    }
    .streamlit-expanderHeader svg { fill: rgba(74, 63, 107, 0.35) !important; }
    .streamlit-expanderContent {
        border: 1px solid rgba(200, 180, 230, 0.1) !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
        background: rgba(255, 255, 255, 0.4) !important;
        padding: 0.75rem 1rem !important;
    }

    /* ─── Code Blocks ──────────────────────────────────────────────────────── */
    .stCode {
        background: linear-gradient(145deg, #ede8f5, #e8e2f2) !important;
        border-radius: 10px !important;
        border: 1px solid rgba(200, 180, 230, 0.12) !important;
    }
    .stCode code {
        color: #3D2E5C !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.8rem !important;
    }

    /* ─── Info / Success / Error / Warning ─────────────────────────────────── */
    .stAlert {
        border-radius: 12px !important;
        border: 1px solid rgba(200, 180, 230, 0.12) !important;
        background: rgba(255, 255, 255, 0.5) !important;
    }
    .stAlert > div { color: #5D5278 !important; }
    div[data-testid="stAlert"] {
        border: 1px solid rgba(200, 180, 230, 0.12) !important;
        background: rgba(255, 255, 255, 0.5) !important;
        border-radius: 12px !important;
        padding: 0.75rem !important;
    }
    div[data-testid="stAlert"] svg { fill: rgba(74, 63, 107, 0.4) !important; }
    .stInfo { background: rgba(199, 210, 254, 0.2) !important; border-color: rgba(199, 210, 254, 0.3) !important; }
    .stSuccess { background: rgba(167, 243, 208, 0.2) !important; border-color: rgba(167, 243, 208, 0.3) !important; }
    .stError { background: rgba(254, 202, 202, 0.2) !important; border-color: rgba(254, 202, 202, 0.3) !important; }
    .stWarning { background: rgba(254, 215, 170, 0.2) !important; border-color: rgba(254, 215, 170, 0.3) !important; }

    /* ─── Dividers ─────────────────────────────────────────────────────────── */
    hr { border-color: rgba(200, 180, 230, 0.12) !important; margin: 0.9rem 0 !important; }

    /* ─── Metadata columns ─────────────────────────────────────────────────── */
    .stMarkdown p strong { color: #5D5278; font-weight: 500; }

    /* ─── Animations ───────────────────────────────────────────────────────── */
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes confettiDrop {
        0% { transform: translateY(-20px) rotate(0deg); opacity: 0; }
        20% { opacity: 1; }
        100% { transform: translateY(100px) rotate(720deg); opacity: 0; }
    }
    @keyframes celebrationPop {
        0% { transform: scale(0.5) perspective(400px) translateZ(-40px); opacity: 0; }
        60% { transform: scale(1.08) perspective(400px) translateZ(8px); opacity: 1; }
        100% { transform: scale(1) perspective(400px) translateZ(0); opacity: 1; }
    }
    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-4px); }
    }

    /* ─── Fade-in for panels ─────────────────────────────────────────────── */
    div[data-testid="stVerticalBlock"] > div:first-child {
        animation: fadeSlideUp 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* ─── Caption styling ──────────────────────────────────────────────────── */
    .stCaption { color: rgba(74, 63, 107, 0.4) !important; font-size: 0.8rem !important; }

    /* ─── Success message after passing ────────────────────────────────────── */
    .stSuccess p { color: #3D8A6F !important; font-weight: 600 !important; }

    /* ─── Level progress container ─────────────────────────────────────────── */
    .row-widget.stHorizontal { gap: 0.3rem !important; }

    /* ─── Domain Label ─────────────────────────────────────────────────────── */
    .domain-label {
        text-align: right;
        font-size: 0.8rem;
        color: rgba(74, 63, 107, 0.5);
        margin-top: 0.25rem;
    }
    .domain-label strong { color: #3D2E5C; }

    /* ─── Footer Text ──────────────────────────────────────────────────────── */
    .footer-text {
        text-align: center;
        color: rgba(74, 63, 107, 0.35);
        font-size: 0.8rem;
        padding: 0.5rem 0;
    }

    /* ─── Celebration Modal ────────────────────────────────────────────────── */
    .celebration-overlay {
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(61, 46, 92, 0.4);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        z-index: 9999;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: fadeSlideUp 0.3s ease;
    }
    .celebration-modal {
        background: linear-gradient(145deg, #ffffff, #f8f5ff);
        border: 1px solid rgba(200, 180, 230, 0.2);
        border-radius: 24px;
        padding: 2.5rem 3rem;
        text-align: center;
        max-width: 420px;
        box-shadow:
            0 24px 64px rgba(160, 140, 200, 0.2),
            0 8px 24px rgba(160, 140, 200, 0.1),
            inset 0 1px 0 rgba(255,255,255,0.9);
        animation: celebrationPop 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
        transform: perspective(800px) translateZ(0);
    }
    .celebration-modal .emoji-row {
        font-size: 3rem;
        margin-bottom: 0.5rem;
        animation: float 2s ease-in-out infinite;
    }
    .celebration-modal h2 {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        color: #3D2E5C !important;
        margin-bottom: 0.3rem !important;
    }
    .celebration-modal .sub {
        color: #6D6290;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
        line-height: 1.5;
    }
    .celebration-modal .next-level-btn button {
        background: linear-gradient(145deg, #A78BFA, #D472B5) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.7rem 2rem !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        box-shadow:
            0 8px 20px rgba(167, 139, 250, 0.25),
            inset 0 1px 0 rgba(255,255,255,0.2) !important;
        transition: all 0.3s ease !important;
        cursor: pointer;
        transform: perspective(600px) translateZ(0);
    }
    .celebration-modal .next-level-btn button:hover {
        transform: perspective(600px) translateZ(6px) translateY(-1px);
        box-shadow: 0 12px 28px rgba(167, 139, 250, 0.35) !important;
    }

    /* ─── Confetti pieces ──────────────────────────────────────────────────── */
    .confetti-container {
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        pointer-events: none;
        z-index: 10000;
        overflow: hidden;
    }
    .confetti {
        position: absolute;
        width: 10px;
        height: 10px;
        border-radius: 2px;
        animation: confettiDrop 1.5s ease-in forwards;
    }
</style>
""", unsafe_allow_html=True)


# ─── Session State Initialization ─────────────────────────────────────────────

if "current_level" not in st.session_state:
    st.session_state.current_level = 1
if "cleared_levels" not in st.session_state:
    st.session_state.cleared_levels = set()
if "verdict" not in st.session_state:
    st.session_state.verdict = None
if "live_output" not in st.session_state:
    st.session_state.live_output = None
if "student_prompt" not in st.session_state:
    st.session_state.student_prompt = ""
if "domain" not in st.session_state:
    st.session_state.domain = "Customer Support"
if "grading" not in st.session_state:
    st.session_state.grading = False
if "revision_count" not in st.session_state:
    st.session_state.revision_count = {}
if "raw_examiner" not in st.session_state:
    st.session_state.raw_examiner = None
if "show_celebration" not in st.session_state:
    st.session_state.show_celebration = False
if "just_passed_level" not in st.session_state:
    st.session_state.just_passed_level = None
if "last_verdict_type" not in st.session_state:
    st.session_state.last_verdict_type = None


# ─── Helper Functions ─────────────────────────────────────────────────────────

def get_status(level_id: int) -> str:
    """Get the status of a level: 'passed', 'active', or 'locked'."""
    if level_id in st.session_state.cleared_levels:
        return "passed"
    elif level_id == st.session_state.current_level:
        return "active"
    else:
        return "locked"


def can_access_level(level_id: int) -> bool:
    """Check if a level is accessible (passed or active or previous passed)."""
    if level_id in st.session_state.cleared_levels:
        return True
    if level_id == st.session_state.current_level:
        return True
    for i in range(1, level_id):
        if i not in st.session_state.cleared_levels:
            return False
    return level_id <= len(LEVELS)


def run_grade():
    """Run the student's prompt through the pipeline and get a verdict."""
    level = get_level(st.session_state.current_level)
    if not level:
        st.error("Invalid level")
        return

    student_prompt = st.session_state.student_prompt.strip()
    if not student_prompt:
        st.warning("Please write a prompt first.")
        return

    st.session_state.grading = True

    try:
        with st.spinner("Running your prompt..."):
            live_output = run_prompt(student_prompt, level["sample_input"])
            st.session_state.live_output = live_output

        with st.spinner("Examiner is grading your prompt..."):
            verdict = grade_prompt(
                level_id=st.session_state.current_level,
                student_prompt=student_prompt,
                sample_input=level["sample_input"],
                live_output=live_output
            )
            st.session_state.verdict = verdict
            st.session_state.raw_examiner = verdict.get("_raw_examiner_response", "")
            st.session_state.last_verdict_type = verdict.get("verdict", "revise")

            level_key = f"level_{st.session_state.current_level}"
            if level_key not in st.session_state.revision_count:
                st.session_state.revision_count[level_key] = 0
            st.session_state.revision_count[level_key] += 1

            if verdict.get("verdict") == "pass":
                passed_level = st.session_state.current_level
                st.session_state.cleared_levels.add(passed_level)
                st.session_state.just_passed_level = passed_level
                st.session_state.show_celebration = True

    except Exception as e:
        st.error(f"Error during grading: {str(e)}")
        st.session_state.verdict = {
            "level": st.session_state.current_level,
            "principles": [],
            "ran_ok": False,
            "verdict": "error",
            "error": str(e)
        }

    st.session_state.grading = False


def dismiss_celebration():
    """Dismiss the celebration modal and advance to next level."""
    st.session_state.show_celebration = False
    if st.session_state.just_passed_level and st.session_state.just_passed_level < len(LEVELS):
        st.session_state.current_level = st.session_state.just_passed_level + 1
        st.session_state.verdict = None
        st.session_state.live_output = None
        st.session_state.student_prompt = ""
        st.session_state.raw_examiner = None
    st.session_state.just_passed_level = None


def switch_level(level_id: int):
    """Switch to a different level."""
    if can_access_level(level_id):
        st.session_state.current_level = level_id
        st.session_state.verdict = None
        st.session_state.live_output = None
        st.session_state.student_prompt = ""
        st.session_state.raw_examiner = None
        st.session_state.show_celebration = False
        st.session_state.just_passed_level = None


# ─── Celebration Modal (auto-hides after pass, shows inline) ──────────────

if st.session_state.show_celebration and st.session_state.just_passed_level:
    passed_lid = st.session_state.just_passed_level
    level_name = get_level(passed_lid)["name"]
    next_level_exists = passed_lid < len(LEVELS)

    # Confetti pieces - decorative only, no interaction
    import random
    confetti_pieces = ""
    colors = ["#A78BFA", "#F472B6", "#34D399", "#FBBF24", "#60A5FA", "#F87171"]
    for i in range(30):
        c = random.choice(colors)
        left = random.randint(5, 95)
        delay = round(random.uniform(0, 0.8), 2)
        size = random.randint(6, 12)
        confetti_pieces += f'<div class="confetti" style="left:{left}%;background:{c};animation-delay:{delay}s;width:{size}px;height:{size}px;"></div>'

    # Show decorative confetti in background (pointer-events: none)
    st.markdown(
        f'<div class="confetti-container">{confetti_pieces}</div>',
        unsafe_allow_html=True
    )

    # Show inline celebration banner with action buttons
    st.markdown("---")
    st.markdown(
        f"""
        <div style="text-align:center;padding:1.5rem 0 0.5rem 0;animation:celebrationPop 0.5s cubic-bezier(0.34,1.56,0.64,1);">
            <div style="font-size:3rem;margin-bottom:0.5rem;">🎉🌟✨</div>
            <h2 style="font-size:1.6rem;font-weight:800;color:#3D2E5C;margin-bottom:0.3rem;">Level {passed_lid} Complete!</h2>
            <p style="color:#6D6290;font-size:0.95rem;margin-bottom:1.5rem;">
                <strong>"{level_name}"</strong><br>
                All principles satisfied &mdash; you earned this promotion!
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Action buttons below the celebration banner
    col_left, col_mid, col_right = st.columns([1, 2, 1])
    with col_mid:
        if next_level_exists:
            sub1, sub2 = st.columns(2)
            with sub1:
                if st.button("🚀 Next Level", key=f"celeb_next_{passed_lid}", use_container_width=True, type="primary"):
                    st.session_state.show_celebration = False
                    st.session_state.current_level = passed_lid + 1
                    st.session_state.verdict = None
                    st.session_state.live_output = None
                    st.session_state.student_prompt = ""
                    st.session_state.raw_examiner = None
                    st.session_state.just_passed_level = None
                    st.rerun()
            with sub2:
                if st.button("Stay Here", key=f"celeb_stay_{passed_lid}", use_container_width=True):
                    st.session_state.show_celebration = False
                    st.session_state.just_passed_level = None
                    st.rerun()
        else:
            if st.button("🎊 All Levels Complete! Congratulations!", key="celeb_all_done", use_container_width=True, type="primary"):
                st.session_state.show_celebration = False
                st.session_state.just_passed_level = None
                st.rerun()


# ─── Header ───────────────────────────────────────────────────────────────────

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown('<div class="main-header">🏥 <span class="gradient">Prompt Doctor</span></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">'
        'The escalating prompt dojo &mdash; you write prompts; an AI examiner decides when you\'ve earned the next level.'
        '</div>',
        unsafe_allow_html=True
    )
with col2:
    domain_idx = DOMAINS.index(st.session_state.domain) if st.session_state.domain in DOMAINS else 0
    selected_domain = st.selectbox(
        "Your Domain",
        DOMAINS,
        index=domain_idx,
        key="domain_selector",
        label_visibility="collapsed"
    )
    st.session_state.domain = selected_domain
    st.markdown(
        f'<div class="domain-label">'
        f'Domain: <strong>{selected_domain}</strong></div>',
        unsafe_allow_html=True
    )

# ─── Main Two-Panel Layout ────────────────────────────────────────────────────

left_col, right_col = st.columns([1, 1])

# ─── LEFT PANEL: Level Info + Prompt Editor ──────────────────────────────────

with left_col:
    st.markdown("### 📊 Level Progress")

    progress_cols = st.columns(len(LEVELS))
    for i, level in enumerate(LEVELS):
        lid = level["id"]
        status = get_status(lid)
        with progress_cols[i]:
            if status == "passed":
                st.button(
                    f"✅ L{lid}",
                    key=f"level_btn_{lid}",
                    help=f"Level {lid}: {level['name']} (Passed)",
                    use_container_width=True,
                    on_click=switch_level,
                    args=(lid,),
                    type="secondary"
                )
            elif status == "active":
                st.button(
                    f"🔴 L{lid}",
                    key=f"level_btn_{lid}",
                    help=f"Level {lid}: {level['name']} (Active)",
                    use_container_width=True,
                    on_click=switch_level,
                    args=(lid,),
                    type="primary"
                )
            else:
                st.button(
                    f"🔒 L{lid}",
                    key=f"level_btn_{lid}",
                    help=f"Level {lid}: {level['name']} (Locked)",
                    use_container_width=True,
                    disabled=True
                )

    current_level = get_level(st.session_state.current_level)
    if current_level:
        status = get_status(current_level["id"])

        level_card_class = f"level-card {status}"
        st.markdown(f'<div class="{level_card_class}">', unsafe_allow_html=True)
        st.markdown(f"### Level {current_level['id']}: {current_level['name']}")
        st.markdown(current_level["description"])

        st.markdown("**📋 Principles being judged:**")
        for p in current_level["principles"]:
            st.markdown(f"- ✅ **{p['label']}**")
            st.caption(p["description"])

        level_key = f"level_{current_level['id']}"
        rev_count = st.session_state.revision_count.get(level_key, 0)
        if rev_count > 0:
            st.markdown(f"*Revisions submitted: {rev_count}*")

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("### 📝 Task")
        st.markdown(current_level["task"])

        with st.expander("📄 Sample Input", expanded=True):
            st.code(current_level["sample_input"], language="text", wrap_lines=True)

        st.markdown("### ✍️ Your Prompt")
        st.markdown("Write a prompt that the AI will execute on the sample input above.")

        prompt = st.text_area(
            "Prompt Editor",
            value=st.session_state.student_prompt,
            height=250,
            placeholder="Write your prompt here...\n\nExample: You are a customer support agent. Respond to the customer's email...",
            label_visibility="collapsed",
            key="prompt_editor"
        )
        st.session_state.student_prompt = prompt

        is_passed = current_level["id"] in st.session_state.cleared_levels
        submit_disabled = st.session_state.grading or is_passed

        if st.button(
            "🚀 Submit for Grading" if not st.session_state.grading else "⏳ Grading...",
            disabled=submit_disabled,
            key="submit_grade",
            type="primary",
            use_container_width=True
        ):
            if not submit_disabled:
                run_grade()
                st.rerun()

        if is_passed and not st.session_state.show_celebration:
            st.success(f"🎉 Level {current_level['id']} Passed! Move to Level {current_level['id'] + 1} if available.")

# ─── RIGHT PANEL: Verdict + Live Output ──────────────────────────────────────

with right_col:
    st.markdown("### 🔍 Examiner Verdict")

    verdict = st.session_state.verdict
    live_output = st.session_state.live_output

    if verdict is None:
        st.info("Write a prompt on the left and submit it for grading. The examiner will return its verdict here.")

        with st.expander("📖 What the examiner checks", expanded=True):
            if current_level:
                st.markdown("The examiner grades your prompt against these principles:")
                for p in current_level["principles"]:
                    st.markdown(f"- **{p['label']}**")
                st.markdown("")
                st.markdown("The examiner will:")
                st.markdown("1. Quote the exact weak phrase for each failed principle")
                st.markdown("2. Ask one pointed question per gap")
                st.markdown("3. **Never** write or fix your prompt for you")
                st.markdown("4. Return a structured JSON verdict")

    elif verdict.get("verdict") == "error":
        st.error("⚠️ Examiner Error")
        st.markdown(f"**Error:** {verdict.get('error', 'Unknown error')}")
        if st.session_state.raw_examiner:
            with st.expander("Raw Examiner Response"):
                st.code(st.session_state.raw_examiner, language="text", wrap_lines=True)

    else:
        verdict_type = verdict.get("verdict", "revise")

        if verdict_type == "pass":
            st.markdown(f'<div class="verdict-pass">✅ PASS &mdash; All principles satisfied!</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="verdict-revise">✗ REVISE &mdash; Some principles need work</div>', unsafe_allow_html=True)

        st.markdown("---")

        st.markdown("#### 📋 Principles Breakdown")

        for principle in verdict.get("principles", []):
            p_name = principle.get("name", "unknown")
            p_pass = principle.get("pass", False)
            p_weakness = principle.get("weakness", "")
            p_question = principle.get("question", "")

            p_label = p_name
            if current_level:
                for p_def in current_level["principles"]:
                    if p_def["name"] == p_name:
                        p_label = p_def["label"]
                        break

            if p_pass:
                st.markdown(f'<div class="principle-pass">✅ {p_label}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="principle-fail">❌ {p_label}</div>', unsafe_allow_html=True)

                if p_weakness:
                    st.markdown(
                        f'<div class="weakness-box"><strong>Weakness:</strong> {p_weakness}</div>',
                        unsafe_allow_html=True
                    )

                if p_question:
                    st.markdown(
                        f'<div class="question-box"><strong>💡 Question to consider:</strong> {p_question}</div>',
                        unsafe_allow_html=True
                    )

        st.markdown("---")
        meta_col1, meta_col2 = st.columns(2)
        with meta_col1:
            st.markdown(f"**Level:** {verdict.get('level', '?')}")
        with meta_col2:
            st.markdown(f"**Ran OK:** {'✅' if verdict.get('ran_ok') else '❌'}")

        level_key = f"level_{st.session_state.current_level}"
        rev_count = st.session_state.revision_count.get(level_key, 0)
        if rev_count > 0:
            st.markdown(f"**Revisions this level:** {rev_count}")

        if st.session_state.raw_examiner:
            with st.expander("Raw Examiner Response"):
                st.code(st.session_state.raw_examiner, language="text", wrap_lines=True)

    st.markdown("### 📤 Live Model Output")

    if live_output:
        st.markdown(
            f'<div class="output-box">{live_output}</div>',
            unsafe_allow_html=True
        )

        with st.expander("Copy output", expanded=False):
            st.text_area("Output text", value=live_output, height=150, label_visibility="collapsed")

    else:
        st.info("Run your prompt to see the model's output here.")

# ─── Footer ───────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    '<div class="footer-text">'
    'Prompt Doctor &mdash; A GenAI & Agentic AI Engineering Lab &nbsp;|&nbsp; '
    'The doctor only diagnoses; every cure is a prompt you type yourself.'
    '</div>',
    unsafe_allow_html=True
)