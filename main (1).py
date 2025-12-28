import os
import flet as ft
import requests
from dotenv import load_dotenv
from google import genai  # Modern v2.0 SDK
from googleapiclient.discovery import build

# 1. LOAD CONFIGURATION
load_dotenv()
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
YT_KEY = os.getenv("YOUTUBE_API_KEY")

# 2. INITIALIZE CLIENTS
# The new Client automatically handles API keys
client = genai.Client(api_key=GEMINI_KEY)
youtube = build("youtube", "v3", developerKey=YT_KEY)

def main(page: ft.Page):
    # --- APP SETTINGS (Flet v1 Style) ---
    page.title = "Bridge: AI Crypto Hub"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 420
    page.window_height = 850
    page.window_icon = "/logo.png"

    # State Management
    user_xp = 0

    # --- UI COMPONENTS ---
    xp_display = ft.Text(f"⭐ {user_xp} XP", weight="bold", color="amber")
    chat_history = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)
    video_results = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)

    # --- FEATURE 1: AI GUIDE (Gemini 2.0 Flash) ---
    def get_ai_advice(e):
        user_prompt = chat_input.value
        if not user_prompt: return
        
        chat_history.controls.append(ft.Text(f"You: {user_prompt}", color="blue400"))
        chat_input.value = ""
        page.update()

        try:
            # New generate_content syntax for 2025 SDK
            response = client.models.generate_content(
                model="gemini-2.0-flash", 
                contents=f"You are Bridge AI crypto mentor. Answer: {user_prompt}"
            )
            chat_history.controls.append(
                ft.Container(ft.Text(response.text), bgcolor="white10", padding=15, border_radius=15)
            )
        except Exception as ex:
            chat_history.controls.append(ft.Text(f"AI Error: {ex}", color="red"))
        page.update()

    # --- FEATURE 2: ACADEMY (YouTube API) ---
    def search_youtube(e):
        query = search_input.value
        if not query: return
        
        try:
            request = youtube.search().list(q=f"crypto {query}", part="snippet", type="video", maxResults=2)
            response = request.execute()
            
            video_results.controls.clear()
            for item in response.get("items", []):
                title = item["snippet"]["title"]
                video_id = item["id"]["videoId"]
                url = f"https://www.youtube.com/watch?v={video_id}"
                
                video_results.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Text(title, weight="bold"),
                            ft.Button("Watch & Earn 50 XP", on_click=lambda _, u=url: page.launch_url(u))
                        ]), padding=10, bgcolor="white10", border_radius=10
                    )
                )
        except:
            page.snack_bar = ft.SnackBar(ft.Text("YouTube API Error"))
            page.snack_bar.open = True
        page.update()

    # --- NAVIGATION ---
    def on_nav(e):
        idx = e.control.selected_index
        ai_view.visible = (idx == 0)
        academy_view.visible = (idx == 1)
        page.update()

    # --- PAGE VIEWS ---
    chat_input = ft.TextField(hint_text="Ask Bridge AI...", expand=True, on_submit=get_ai_advice)
    ai_view = ft.Column([
        ft.Text("AI Guide", size=24, weight="bold"),
        chat_history,
        ft.Row([chat_input, ft.IconButton("send", on_click=get_ai_advice)])
    ], expand=True)

    search_input = ft.TextField(hint_text="Search topic...", expand=True, on_submit=search_youtube)
    academy_view = ft.Column([
        ft.Text("Academy", size=24, weight="bold"),
        ft.Row([search_input, ft.IconButton("search", on_click=search_youtube)]),
        video_results
    ], visible=False, expand=True)

    # Layout
    page.navigation_bar = ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(
                icon="auto_awesome",
                label="AI"
            ),
            ft.NavigationBarDestination(
                icon="school",
                label="Learn"
            ),
        ],
        on_change=on_nav
    )

    page.add(
        ft.Row([
            ft.Image(src="/logo.png", width=40),
            ft.Container(expand=True),  # FIX: Replaces ft.Spacer()
            xp_display
        ]),
        ft.Divider(),
        ai_view, 
        academy_view
    )

# --- APP START (Flet v1 Style) ---
if __name__ == "__main__":
    ft.run(main=main, assets_dir="assets")