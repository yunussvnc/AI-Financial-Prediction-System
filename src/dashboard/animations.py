"""
Dashboard Animasyonları ve Geçiş Efektleri
"""
import streamlit as st
import time
import threading
from typing import Dict, List, Optional, Callable
import json


class AnimationManager:
    """Animasyon yöneticisi"""
    
    def __init__(self):
        self.animations = {}
        self.is_animating = False
    
    def add_css_animations(self):
        """CSS animasyonları ekler"""
        st.markdown("""
        <style>
        /* Fade In Animasyonu */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .fade-in {
            animation: fadeIn 0.6s ease-out;
        }
        
        /* Slide In Animasyonu */
        @keyframes slideIn {
            from { transform: translateX(-100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        .slide-in {
            animation: slideIn 0.8s ease-out;
        }
        
        /* Scale In Animasyonu */
        @keyframes scaleIn {
            from { transform: scale(0.8); opacity: 0; }
            to { transform: scale(1); opacity: 1; }
        }
        
        .scale-in {
            animation: scaleIn 0.5s ease-out;
        }
        
        /* Bounce Animasyonu */
        @keyframes bounce {
            0%, 20%, 53%, 80%, 100% { transform: translate3d(0,0,0); }
            40%, 43% { transform: translate3d(0, -30px, 0); }
            70% { transform: translate3d(0, -15px, 0); }
            90% { transform: translate3d(0, -4px, 0); }
        }
        
        .bounce {
            animation: bounce 1s ease-in-out;
        }
        
        /* Pulse Animasyonu */
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        .pulse {
            animation: pulse 2s infinite;
        }
        
        /* Shake Animasyonu */
        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            10%, 30%, 50%, 70%, 90% { transform: translateX(-10px); }
            20%, 40%, 60%, 80% { transform: translateX(10px); }
        }
        
        .shake {
            animation: shake 0.8s ease-in-out;
        }
        
        /* Rotate Animasyonu */
        @keyframes rotate {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        
        .rotate {
            animation: rotate 2s linear infinite;
        }
        
        /* Hover Efektleri */
        .hover-lift {
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .hover-lift:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        }
        
        .hover-scale {
            transition: transform 0.3s ease;
        }
        
        .hover-scale:hover {
            transform: scale(1.05);
        }
        
        .hover-glow {
            transition: box-shadow 0.3s ease;
        }
        
        .hover-glow:hover {
            box-shadow: 0 0 20px rgba(0,123,255,0.5);
        }
        
        /* Loading Animasyonları */
        .loading-dots {
            display: inline-block;
        }
        
        .loading-dots::after {
            content: '';
            animation: dots 1.5s steps(5, end) infinite;
        }
        
        @keyframes dots {
            0%, 20% { content: ''; }
            40% { content: '.'; }
            60% { content: '..'; }
            80%, 100% { content: '...'; }
        }
        
        .loading-spinner {
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #3498db;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Progress Bar Animasyonu */
        .progress-bar-animated {
            background: linear-gradient(90deg, #007bff, #0056b3);
            background-size: 200% 100%;
            animation: progress-animation 2s ease-in-out infinite;
        }
        
        @keyframes progress-animation {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        /* Typing Animasyonu */
        .typing {
            overflow: hidden;
            border-right: 2px solid #000;
            white-space: nowrap;
            animation: typing 3.5s steps(40, end), blink-caret 0.75s step-end infinite;
        }
        
        @keyframes typing {
            from { width: 0; }
            to { width: 100%; }
        }
        
        @keyframes blink-caret {
            from, to { border-color: transparent; }
            50% { border-color: #000; }
        }
        
        /* Card Flip Animasyonu */
        .card-flip {
            perspective: 1000px;
        }
        
        .card-flip-inner {
            position: relative;
            width: 100%;
            height: 100%;
            text-align: center;
            transition: transform 0.8s;
            transform-style: preserve-3d;
        }
        
        .card-flip:hover .card-flip-inner {
            transform: rotateY(180deg);
        }
        
        .card-front, .card-back {
            position: absolute;
            width: 100%;
            height: 100%;
            backface-visibility: hidden;
        }
        
        .card-back {
            transform: rotateY(180deg);
        }
        
        /* Parallax Efekti */
        .parallax {
            background-attachment: fixed;
            background-position: center;
            background-repeat: no-repeat;
            background-size: cover;
        }
        
        /* Smooth Scroll */
        html {
            scroll-behavior: smooth;
        }
        
        /* Focus Efektleri */
        .focus-ring:focus {
            outline: 2px solid #007bff;
            outline-offset: 2px;
        }
        
        /* Dark Mode Geçişi */
        .dark-mode-transition {
            transition: background-color 0.3s ease, color 0.3s ease;
        }
        
        /* Responsive Animasyonlar */
        @media (max-width: 768px) {
            .fade-in { animation-duration: 0.4s; }
            .slide-in { animation-duration: 0.6s; }
            .scale-in { animation-duration: 0.3s; }
        }
        
        /* Reduced Motion Desteği */
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }
        </style>
        """, unsafe_allow_html=True)
    
    def create_animated_header(self, title: str, subtitle: str = ""):
        """Animasyonlu başlık oluşturur"""
        st.markdown(f"""
        <div class="fade-in" style="text-align: center; margin: 2rem 0;">
            <h1 class="typing" style="font-size: 3rem; margin-bottom: 1rem;">
                {title}
            </h1>
            {f'<p class="fade-in" style="font-size: 1.2rem; opacity: 0.8; animation-delay: 0.5s;">{subtitle}</p>' if subtitle else ''}
        </div>
        """, unsafe_allow_html=True)
    
    def create_animated_card(self, title: str, content: str, animation: str = "fade-in"):
        """Animasyonlu kart oluşturur"""
        st.markdown(f"""
        <div class="{animation} hover-lift" style="
            background: white;
            padding: 1.5rem;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin: 1rem 0;
            border-left: 5px solid #007bff;
        ">
            <h3 style="margin: 0 0 1rem 0; color: #007bff;">{title}</h3>
            <p style="margin: 0; line-height: 1.6;">{content}</p>
        </div>
        """, unsafe_allow_html=True)
    
    def create_loading_animation(self, message: str = "Yükleniyor"):
        """Yükleme animasyonu oluşturur"""
        st.markdown(f"""
        <div style="text-align: center; padding: 2rem;">
            <div class="loading-spinner" style="margin: 0 auto 1rem auto;"></div>
            <p class="loading-dots">{message}</p>
        </div>
        """, unsafe_allow_html=True)
    
    def create_progress_animation(self, progress: float, message: str = "İşlem devam ediyor"):
        """İlerleme animasyonu oluşturur"""
        st.markdown(f"""
        <div style="margin: 1rem 0;">
            <p style="margin-bottom: 0.5rem;">{message}</p>
            <div style="
                width: 100%;
                height: 20px;
                background: #f0f0f0;
                border-radius: 10px;
                overflow: hidden;
            ">
                <div class="progress-bar-animated" style="
                    width: {progress * 100}%;
                    height: 100%;
                    border-radius: 10px;
                "></div>
            </div>
            <p style="text-align: center; margin-top: 0.5rem; font-size: 0.9rem;">
                {progress * 100:.1f}%
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def create_flip_card(self, front_content: str, back_content: str):
        """Çevrilebilir kart oluşturur"""
        st.markdown(f"""
        <div class="card-flip" style="width: 300px; height: 200px; margin: 1rem auto;">
            <div class="card-flip-inner">
                <div class="card-front" style="
                    background: white;
                    border-radius: 15px;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    padding: 1.5rem;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                ">
                    {front_content}
                </div>
                <div class="card-back" style="
                    background: #007bff;
                    color: white;
                    border-radius: 15px;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    padding: 1.5rem;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                ">
                    {back_content}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def create_counter_animation(self, target_value: int, duration: int = 2000):
        """Sayaç animasyonu oluşturur"""
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem;">
            <span id="counter" style="font-size: 3rem; font-weight: bold; color: #007bff;">0</span>
        </div>
        
        <script>
        function animateCounter(target, duration) {{
            let start = 0;
            const increment = target / (duration / 16);
            
            function updateCounter() {{
                start += increment;
                if (start < target) {{
                    document.getElementById('counter').textContent = Math.floor(start);
                    requestAnimationFrame(updateCounter);
                }} else {{
                    document.getElementById('counter').textContent = target;
                }}
            }}
            
            updateCounter();
        }}
        
        animateCounter({target_value}, {duration});
        </script>
        """, unsafe_allow_html=True)
    
    def create_parallax_section(self, background_image: str, content: str):
        """Parallax bölüm oluşturur"""
        st.markdown(f"""
        <div class="parallax" style="
            background-image: url('{background_image}');
            height: 400px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            text-align: center;
        ">
            <div style="background: rgba(0,0,0,0.5); padding: 2rem; border-radius: 15px;">
                {content}
            </div>
        </div>
        """, unsafe_allow_html=True)


class InteractiveEffects:
    """İnteraktif efektler"""
    
    @staticmethod
    def create_hover_effect(element_id: str, effect_type: str = "lift"):
        """Hover efekti oluşturur"""
        effects = {
            "lift": "transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.15);",
            "scale": "transform: scale(1.05);",
            "glow": "box-shadow: 0 0 20px rgba(0,123,255,0.5);",
            "shake": "animation: shake 0.8s ease-in-out;"
        }
        
        st.markdown(f"""
        <style>
        #{element_id}:hover {{
            {effects.get(effect_type, effects["lift"])}
            transition: all 0.3s ease;
        }}
        </style>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_click_effect(element_id: str):
        """Tıklama efekti oluşturur"""
        st.markdown(f"""
        <script>
        document.getElementById('{element_id}').addEventListener('click', function() {{
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {{
                this.style.transform = 'scale(1)';
            }}, 150);
        }});
        </script>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_scroll_animation():
        """Kaydırma animasyonu oluşturur"""
        st.markdown("""
        <script>
        function revealOnScroll() {
            const elements = document.querySelectorAll('.scroll-reveal');
            elements.forEach(element => {
                const elementTop = element.getBoundingClientRect().top;
                const elementVisible = 150;
                
                if (elementTop < window.innerHeight - elementVisible) {
                    element.classList.add('fade-in');
                }
            });
        }
        
        window.addEventListener('scroll', revealOnScroll);
        </script>
        """, unsafe_allow_html=True)


class NotificationAnimations:
    """Bildirim animasyonları"""
    
    @staticmethod
    def create_toast_notification(message: str, type: str = "info", duration: int = 3000):
        """Toast bildirimi oluşturur"""
        colors = {
            "success": "#28a745",
            "error": "#dc3545",
            "warning": "#ffc107",
            "info": "#17a2b8"
        }
        
        st.markdown(f"""
        <div id="toast" style="
            position: fixed;
            top: 20px;
            right: 20px;
            background: {colors.get(type, '#17a2b8')};
            color: white;
            padding: 1rem;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            transform: translateX(100%);
            transition: transform 0.3s ease;
        ">
            {message}
        </div>
        
        <script>
        const toast = document.getElementById('toast');
        setTimeout(() => {{
            toast.style.transform = 'translateX(0)';
        }}, 100);
        
        setTimeout(() => {{
            toast.style.transform = 'translateX(100%)';
        }}, {duration});
        </script>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_progress_notification(message: str, progress: float):
        """İlerleme bildirimi oluşturur"""
        st.markdown(f"""
        <div style="
            background: white;
            border-radius: 10px;
            padding: 1rem;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            margin: 1rem 0;
        ">
            <p style="margin-bottom: 0.5rem;">{message}</p>
            <div style="
                width: 100%;
                height: 8px;
                background: #f0f0f0;
                border-radius: 4px;
                overflow: hidden;
            ">
                <div style="
                    width: {progress * 100}%;
                    height: 100%;
                    background: linear-gradient(90deg, #007bff, #0056b3);
                    border-radius: 4px;
                    transition: width 0.3s ease;
                "></div>
            </div>
        </div>
        """, unsafe_allow_html=True)


class ThemeAnimations:
    """Tema animasyonları"""
    
    @staticmethod
    def create_theme_transition():
        """Tema geçiş animasyonu"""
        st.markdown("""
        <style>
        .theme-transition {
            transition: background-color 0.3s ease, color 0.3s ease;
        }
        
        .dark-theme {
            background-color: #1a1a1a !important;
            color: #ffffff !important;
        }
        
        .light-theme {
            background-color: #ffffff !important;
            color: #000000 !important;
        }
        </style>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_color_palette_animation():
        """Renk paleti animasyonu"""
        st.markdown("""
        <style>
        .color-palette {
            display: flex;
            gap: 1rem;
            margin: 1rem 0;
        }
        
        .color-swatch {
            width: 50px;
            height: 50px;
            border-radius: 50%;
            cursor: pointer;
            transition: transform 0.3s ease;
        }
        
        .color-swatch:hover {
            transform: scale(1.2);
        }
        
        .color-swatch.active {
            border: 3px solid #333;
        }
        </style>
        """, unsafe_allow_html=True)


# Test fonksiyonu
if __name__ == "__main__":
    # Animasyon yöneticisi testi
    anim_manager = AnimationManager()
    anim_manager.add_css_animations()
    
    print("Animasyon modülleri yüklendi")
    
    # Test animasyonları
    anim_manager.create_animated_header("Test Başlık", "Test Alt Başlık")
    anim_manager.create_animated_card("Test Kart", "Test içerik")
    anim_manager.create_loading_animation("Test yükleniyor")
    
    print("Animasyon testleri tamamlandı") 