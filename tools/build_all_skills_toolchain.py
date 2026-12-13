#!/usr/bin/env python3
"""
tools/build_all_skills_toolchain.py

Builds the 6-lane animated Engineering Stack SVGs (Dark + Light)
- Standardized to high-impact visual proportions (viewBox="0 0 1120 880")
- Fixes right-edge overflow with 66px safe border margin
- 58x58 substantial skill badges with +40% enlarged icon vector scale
- 15-18px readable typography with zero text collision
"""

import urllib.request
import os
import re
import base64
import xml.etree.ElementTree as ET
from profile_design import palette, header, SANS

CACHE_DIR = os.path.join(os.path.dirname(__file__), "skillicons_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# List of skill definitions: (lane_idx, col_idx, id, display_label, is_primary, icon_dark, icon_light)
SKILLS = [
    # ─── Lane 01: CLIENT & UI (Y=150) ───
    (1, 0, "Flutter", "Flutter", True, "Flutter-Dark.svg", "Flutter-Light.svg"),
    (1, 1, "Dart", "Dart", False, "Dart-Dark.svg", "Dart-Light.svg"),
    (1, 2, "React", "React", False, "CUSTOM_REACT", "CUSTOM_REACT"),
    (1, 3, "TypeScript", "TypeScript", True, "TypeScript.svg", "TypeScript.svg"),
    (1, 4, "JavaScript", "JavaScript", False, "JavaScript.svg", "JavaScript.svg"),
    (1, 5, "HTML5", "HTML5", False, "HTML.svg", "HTML.svg"),
    (1, 6, "CSS3", "CSS3", False, "CSS.svg", "CSS.svg"),
    (1, 7, "Tailwind", "Tailwind\nCSS", False, "TailwindCSS-Dark.svg", "TailwindCSS-Light.svg"),
    (1, 8, "Vite", "Vite", False, "Vite-Dark.svg", "Vite-Light.svg"),

    # ─── Lane 02: BACKEND & LANGUAGES (Y=275) ───
    (2, 0, "NodeJS", "Node.js", True, "NodeJS-Dark.svg", "NodeJS-Light.svg"),
    (2, 1, "Express", "Express", False, "ExpressJS-Dark.svg", "ExpressJS-Light.svg"),
    (2, 2, "SocketIO", "Socket.IO", False, "CUSTOM_SOCKETIO", "CUSTOM_SOCKETIO"),
    (2, 3, "Java", "Java", True, "Java-Dark.svg", "Java-Light.svg"),
    (2, 4, "SpringBoot", "Spring\nBoot", True, "CUSTOM_SPRING_BOOT", "CUSTOM_SPRING_BOOT"),
    (2, 5, "Python", "Python", False, "Python-Dark.svg", "Python-Light.svg"),
    (2, 6, "FastAPI", "FastAPI", False, "CUSTOM_FASTAPI", "CUSTOM_FASTAPI"),
    (2, 7, "CPP", "C++", True, "CPP.svg", "CPP.svg"),
    (2, 8, "C", "C", False, "C.svg", "C.svg"),
    (2, 9, "Kotlin", "Kotlin", False, "Kotlin-Dark.svg", "Kotlin-Light.svg"),
    (2, 10, "Lua", "Lua", False, "CUSTOM_LUA", "CUSTOM_LUA"),
    (2, 11, "JWT", "JWT", False, "CUSTOM_JWT", "CUSTOM_JWT"),

    # ─── Lane 03: DATA & PERSISTENCE (Y=400) ───
    (3, 0, "PostgreSQL", "PostgreSQL", True, "PostgreSQL-Dark.svg", "PostgreSQL-Light.svg"),
    (3, 1, "MongoDB", "MongoDB", False, "MongoDB.svg", "MongoDB.svg"),
    (3, 2, "Redis", "Redis", True, "Redis-Dark.svg", "Redis-Light.svg"),
    (3, 3, "MySQL", "MySQL", False, "MySQL-Dark.svg", "MySQL-Light.svg"),
    (3, 4, "SQLite", "SQLite", False, "SQLite.svg", "SQLite.svg"),
    (3, 5, "Prisma", "Prisma", True, "Prisma.svg", "Prisma.svg"),
    (3, 6, "Drizzle", "Drizzle", False, "CUSTOM_DRIZZLE", "CUSTOM_DRIZZLE"),
    (3, 7, "Supabase", "Supabase", False, "Supabase-Dark.svg", "Supabase-Light.svg"),
    (3, 8, "Firebase", "Firebase", False, "Firebase-Dark.svg", "Firebase-Light.svg"),

    (3, 9, "VectorDB", "VectorDB", True, "CUSTOM_VECTOR_DB", "CUSTOM_VECTOR_DB"),

    # ─── Lane 04: CLOUD & DELIVERY (Y=525) ───
    (4, 0, "AWS", "AWS", True, "AWS-Dark.svg", "AWS-Light.svg"),
    (4, 1, "CICD", "CI/CD", False, "GithubActions-Dark.svg", "GithubActions-Light.svg"),
    (4, 2, "GCP", "GCP", True, "GCP-Dark.svg", "GCP-Light.svg"),
    (4, 3, "Vercel", "Vercel", False, "Vercel-Dark.svg", "Vercel-Light.svg"),
    (4, 4, "Docker", "Docker", True, "Docker.svg", "Docker.svg"),
    (4, 5, "Netlify", "Netlify", False, "Netlify-Dark.svg", "Netlify-Light.svg"),
    (4, 6, "Linux", "Linux", True, "Linux-Dark.svg", "Linux-Light.svg"),
    (4, 7, "Render", "Render", False, "CUSTOM_RENDER", "CUSTOM_RENDER"),
    (4, 8, "Cloudflare", "Cloudflare", True, "Cloudflare-Dark.svg", "Cloudflare-Light.svg"),
    (4, 9, "Railway", "Railway", False, "CUSTOM_RAILWAY", "CUSTOM_RAILWAY"),
    (4, 10, "Hostinger", "Hostinger", False, "CUSTOM_HOSTINGER", "CUSTOM_HOSTINGER"),

    # ─── Lane 05: TOOLS & CREATIVE (Y=650) ───
    (5, 0, "Git", "Git", False, "Git.svg", "Git.svg"),
    (5, 1, "GitHub", "GitHub", True, "Github-Dark.svg", "Github-Light.svg"),
    (5, 2, "NPM", "npm", False, "Npm-Dark.svg", "Npm-Light.svg"),
    (5, 3, "Postman", "Postman", True, "Postman.svg", "Postman.svg"),
    (5, 4, "DNS", "DNS", False, "CUSTOM_DNS", "CUSTOM_DNS"),
    (5, 5, "Windows", "Windows", False, "Windows-Dark.svg", "Windows-Light.svg"),
    (5, 6, "macOS", "macOS", False, "CUSTOM_MACOS", "CUSTOM_MACOS"),
    (5, 7, "Figma", "Figma", False, "Figma-Dark.svg", "Figma-Light.svg"),
    (5, 8, "Blender", "Blender", False, "Blender-Dark.svg", "Blender-Light.svg"),
    (5, 9, "Unity", "Unity", False, "Unity-Dark.svg", "Unity-Light.svg"),
    (5, 10, "Roblox", "Roblox\nStudio", False, "RobloxStudio.svg", "RobloxStudio.svg"),

    # ─── Lane 06: AI (Y=775) ───
    (6, 0, "ChatGPT", "ChatGPT\n/ Codex", True, "CUSTOM_OPENAI", "CUSTOM_OPENAI"),
    (6, 1, "Gemini", "Gemini\n/ AGY", False, "CUSTOM_GEMINI", "CUSTOM_GEMINI"),
    (6, 2, "Claude", "Claude\n/ Code", True, "CUSTOM_CLAUDE", "CUSTOM_CLAUDE"),
    (6, 3, "DeepSeek", "DeepSeek", False, "CUSTOM_DEEPSEEK", "CUSTOM_DEEPSEEK"),
    (6, 4, "Perplexity", "Perplexity", False, "CUSTOM_PERPLEXITY", "CUSTOM_PERPLEXITY"),
    (6, 5, "Manus", "Manus", False, "CUSTOM_MANUS", "CUSTOM_MANUS"),
    (6, 6, "MiniMax", "MiniMax", False, "CUSTOM_MINIMAX", "CUSTOM_MINIMAX"),
    (6, 7, "Blackbox", "Blackbox\nAI", False, "CUSTOM_BLACKBOX", "CUSTOM_BLACKBOX"),
    (6, 8, "RAG", "RAG", True, "CUSTOM_RAG", "CUSTOM_RAG"),
]

# 12 aligned columns, 76px pitch; final column retains clearance to the lane terminal
COL_X = [180, 256, 332, 408, 484, 560, 636, 712, 788, 864, 940, 1016]
LANE_Y = {1: 150, 2: 275, 3: 400, 4: 525, 5: 650, 6: 775}

# Category labels
LANE_LABELS = {
    1: ("01", "CLIENT &amp; UI", ""),
    2: ("02", "BACKEND &amp;", "LANGUAGES"),
    3: ("03", "DATA &amp;", "PERSISTENCE"),
    4: ("04", "CLOUD &amp;", "DELIVERY"),
    5: ("05", "TOOLS &amp;", "CREATIVE"),
    6: ("06", "AI TOOLS &amp;", "AGENTS"),
}

def make_badge_from_path(path_d, fill_color, bg_color="#242938", scale=6.6667, translate=(48, 48)):
    return f'''<rect width="256" height="256" rx="60" fill="{bg_color}"/>
<g transform="translate({translate[0]}, {translate[1]}) scale({scale})">
  <path d="{path_d}" fill="{fill_color}"/>
</g>'''

def get_icon_svg(skill_id, filename, is_dark):
    bg = "#242938" if is_dark else "#FFFFFF"
    fg = "#FFFFFF" if is_dark else "#1F2328"

    if filename == "CUSTOM_REACT":
        cyan = "#00D8FF"
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g transform="translate(128, 128)">
  <g fill="none" stroke="{cyan}" stroke-width="9.5">
    <ellipse rx="96" ry="37"/>
    <ellipse rx="96" ry="37" transform="rotate(60)"/>
    <ellipse rx="96" ry="37" transform="rotate(120)"/>
  </g>
  <circle cx="0" cy="0" r="19" fill="{cyan}"/>
</g>'''

    if filename == "CUSTOM_FASTAPI":
        # FastAPI mark from skill-icons, embedded to avoid a runtime download.
        return '''<rect width="256" height="256" rx="60" fill="#049789"/>
<path d="M127.5 41C79.743 41 41 79.743 41 127.5C41 175.257 79.743 214 127.5 214C175.257 214 214 175.257 214 127.5C214 79.743 175.257 41 127.5 41ZM122.993 196.839V142.581H92.8306L136.167 58.1615V112.419H165.203L122.993 196.839Z" fill="white"/>'''

    # Spring Boot brand mark (Simple Icons); vector database and RAG are
    # architectural concepts, so use purpose-built, vendor-neutral glyphs.
    if filename == "CUSTOM_SPRING_BOOT":
        return make_badge_from_path("m23.693 10.7058-4.73-8.1844c-.4094-.7106-1.4166-1.2942-2.2402-1.2942H7.2725c-.819 0-1.8308.5836-2.2402 1.2942L.307 10.7058c-.4095.7106-.4095 1.873 0 2.5837l4.7252 8.189c.4094.7107 1.4166 1.2943 2.2402 1.2943h9.455c.819 0 1.826-.5836 2.2402-1.2942l4.7252-8.189c.4095-.7107.4095-1.8732 0-2.5838zM10.9763 5.7547c0-.5365.4377-.9742.9742-.9742s.9742.4377.9742.9742v5.8217c0 .5366-.4377.9742-.9742.9742s-.9742-.4376-.9742-.9742zm.9742 12.4294c-3.6427 0-6.6077-2.965-6.6077-6.6077.0047-2.0896.993-4.0521 2.6685-5.304a.8657.8657 0 0 1 1.2142.1788.8657.8657 0 0 1-.1788 1.2143c-2.1602 1.6048-2.612 4.6592-1.0072 6.8194 1.6049 2.1603 4.6593 2.612 6.8195 1.0072 1.2378-.9177 1.9673-2.372 1.9673-3.9157a4.8972 4.8972 0 0 0-1.9861-3.925c-.386-.2824-.466-.8284-.1836-1.2143.2824-.386.8283-.466 1.2143-.1835 1.6895 1.2471 2.6826 3.2238 2.6873 5.3228 0 3.6474-2.965 6.6077-6.6077 6.6077z", "#6DB33F", bg)

    if filename == "CUSTOM_VECTOR_DB":
        color = "#48C9B0" if is_dark else "#087F75"
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">
  <ellipse cx="105" cy="69" rx="55" ry="22"/>
  <path d="M50 69V157C50 169 75 179 105 179C121 179 135 176 145 171M50 112C50 124 75 134 105 134C118 134 131 132 141 128"/>
  <path d="M160 99L198 130L164 174L143 139Z"/>
  <path d="M160 99L164 174M143 139L198 130"/>
</g>
<g fill="{color}"><circle cx="160" cy="99" r="10"/><circle cx="198" cy="130" r="10"/><circle cx="164" cy="174" r="10"/><circle cx="143" cy="139" r="10"/></g>'''

    if filename == "CUSTOM_RAG":
        color = "#A78BFA" if is_dark else "#7250B5"
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">
  <path d="M50 48H108L130 70V130H50Z M108 48V70H130 M69 89H109 M69 109H101"/>
  <circle cx="112" cy="143" r="28"/>
  <path d="M132 163L153 184"/>
  <path d="M154 92H190M179 81L190 92L179 103"/>
</g>
<path d="M189 119Q189 148 211 156Q189 164 189 193Q189 164 167 156Q189 148 189 119Z" fill="{color}"/>'''

    # AI Tools
    if filename == "CUSTOM_OPENAI":
        openai_d = "M9.205 8.658v-2.26c0-.19.072-.333.238-.428l4.543-2.616c.619-.357 1.356-.523 2.117-.523 2.854 0 4.662 2.212 4.662 4.566 0 .167 0 .357-.024.547l-4.71-2.759a.797.797 0 00-.856 0l-5.97 3.473zm10.609 8.8V12.06c0-.333-.143-.57-.429-.737l-5.97-3.473 1.95-1.118a.433.433 0 01.476 0l4.543 2.617c1.309.76 2.189 2.378 2.189 3.948 0 1.808-1.07 3.473-2.76 4.163zM7.802 12.703l-1.95-1.142c-.167-.095-.239-.238-.239-.428V5.899c0-2.545 1.95-4.472 4.591-4.472 1 0 1.927.333 2.712.928L8.23 5.067c-.285.166-.428.404-.428.737v6.898zM12 15.128l-2.795-1.57v-3.33L12 8.658l2.795 1.57v3.33L12 15.128zm1.796 7.23c-1 0-1.927-.332-2.712-.927l4.686-2.712c.285-.166.428-.404.428-.737v-6.898l1.974 1.142c.167.095.238.238.238.428v5.233c0 2.545-1.974 4.472-4.614 4.472zm-5.637-5.303l-4.544-2.617c-1.308-.761-2.188-2.378-2.188-3.948A4.482 4.482 0 014.21 6.327v5.423c0 .333.143.571.428.738l5.947 3.449-1.95 1.118a.432.432 0 01-.476 0zm-.262 3.9c-2.688 0-4.662-2.021-4.662-4.519 0-.19.024-.38.047-.57l4.686 2.71c.286.167.571.167.856 0l5.97-3.448v2.26c0 .19-.07.333-.237.428l-4.543 2.616c-.619.357-1.356.523-2.117.523zm5.899 2.83a5.947 5.947 0 005.827-4.756C22.287 18.339 24 15.84 24 13.296c0-1.665-.713-3.282-1.998-4.448.119-.5.19-.999.19-1.498 0-3.401-2.759-5.947-5.946-5.947-.642 0-1.26.095-1.88.31A5.962 5.962 0 0010.205 0a5.947 5.947 0 00-5.827 4.757C1.713 5.447 0 7.945 0 10.49c0 1.666.713 3.283 1.998 4.448-.119.5-.19 1-.19 1.499 0 3.401 2.759 5.946 5.946 5.946.642 0 1.26-.095 1.88-.309a5.96 5.96 0 004.162 1.713z"
        return make_badge_from_path(openai_d, "#10A37F" if is_dark else "#10A37F", bg)

    if filename == "CUSTOM_CLAUDE":
        claude_path = os.path.join(CACHE_DIR, "claude.svg")
        with open(claude_path, "r", encoding="utf-8") as f:
            claude_txt = f.read()
        claude_d = re.search(r'd="([^"]+)"', claude_txt).group(1)
        return make_badge_from_path(claude_d, "#D97706" if is_dark else "#D97706", bg)

    if filename == "CUSTOM_GEMINI":
        gemini_d = "M11.04 19.32Q12 21.51 12 24q0-2.49.93-4.68.96-2.19 2.58-3.81t3.81-2.55Q21.51 12 24 12q-2.49 0-4.68-.93a12.3 12.3 0 0 1-3.81-2.58 12.3 12.3 0 0 1-2.58-3.81Q12 2.49 12 0q0 2.49-.96 4.68-.93 2.19-2.55 3.81a12.3 12.3 0 0 1-3.81 2.58Q2.49 12 0 12q2.49 0 4.68.96 2.19.93 3.81 2.55t2.55 3.81"
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<defs>
  <linearGradient id="{skill_id}_geminiGrad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#4E75F8"/>
    <stop offset="50%" stop-color="#9B72CB"/>
    <stop offset="100%" stop-color="#F37380"/>
  </linearGradient>
</defs>
<g transform="translate(48, 48) scale(6.6667)">
  <path d="{gemini_d}" fill="url(#{skill_id}_geminiGrad)"/>
</g>'''

    if filename == "CUSTOM_DEEPSEEK":
        deepseek_path = os.path.join(CACHE_DIR, "deepseek.svg")
        with open(deepseek_path, "r", encoding="utf-8") as f:
            deepseek_txt = f.read()
        deepseek_d = re.search(r'd="([^"]+)"', deepseek_txt).group(1)
        return make_badge_from_path(deepseek_d, "#0066FF" if is_dark else "#0066FF", bg)

    if filename == "CUSTOM_PERPLEXITY":
        perpl_path = os.path.join(CACHE_DIR, "perplexity.svg")
        with open(perpl_path, "r", encoding="utf-8") as f:
            perpl_txt = f.read()
        perpl_d = re.search(r'd="([^"]+)"', perpl_txt).group(1)
        return make_badge_from_path(perpl_d, "#20B2AA" if is_dark else "#008080", bg)

    if filename == "CUSTOM_MINIMAX":
        minimax_path = os.path.join(CACHE_DIR, "minimax.svg")
        with open(minimax_path, "r", encoding="utf-8") as f:
            minimax_txt = f.read()
        minimax_d = re.search(r'd="([^"]+)"', minimax_txt).group(1)
        return make_badge_from_path(minimax_d, "#E03131" if is_dark else "#E03131", bg)

    if filename == "CUSTOM_MANUS":
        manus_file = "manus_white.png" if is_dark else "manus_dark.png"
        manus_path = os.path.join(CACHE_DIR, manus_file)
        with open(manus_path, "rb") as f:
            manus_b64 = base64.b64encode(f.read()).decode("utf-8")
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g transform="translate(128, 128)">
  <image href="data:image/png;base64,{manus_b64}" x="-62" y="-80" width="124" height="160"/>
</g>'''

    if filename == "CUSTOM_BLACKBOX":
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g transform="translate(128, 128) scale(1.15)">
  <!-- Outer Hexagon Frame -->
  <path d="M -52 -30 L 0 -60 L 52 -30 L 52 30 L 0 60 L -52 30 Z" fill="none" stroke="{fg}" stroke-width="16" stroke-linejoin="miter"/>
  <!-- Left Inward Angled 3D Notch -->
  <path d="M -52 -30 L 0 0 L 52 -30" fill="none" stroke="{fg}" stroke-width="16" stroke-linejoin="miter"/>
  <path d="M 0 0 L 0 60" fill="none" stroke="{fg}" stroke-width="16" stroke-linejoin="miter"/>
  <!-- Hollow inner notch cut -->
  <polygon points="-26,-15 0,-30 26,-15 26,15 0,30 -26,15" fill="{bg}"/>
</g>'''

    if filename == "CUSTOM_LUA":
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<!-- Lua Dashed Orbital Path -->
<circle cx="128" cy="136" r="76" fill="none" stroke="#7A8A9E" stroke-width="2.8" stroke-dasharray="6,6"/>
<!-- Main Blue Planet -->
<circle cx="128" cy="136" r="54" fill="#000080"/>
<!-- Inner Moon Cutout -->
<circle cx="152" cy="112" r="16" fill="#FFFFFF"/>
<!-- Outer Satellite Blue Planet -->
<circle cx="186" cy="78" r="16" fill="#000080"/>'''

    if filename == "CUSTOM_JWT":
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g transform="translate(128, 128) scale(1.3) translate(-50, -50)">
  <path d="M57.5,26.9 L57.5,0 L42.5,0 L42.5,26.9 L50,37.2 L57.5,26.9 Z" fill="#FFFFFF"/>
  <path d="M42.5,73.1 L42.5,100 L57.5,100 L57.5,73.1 L50,62.8 L42.5,73.1 Z" fill="#FFFFFF"/>
  <path d="M57.5,73.1 L73.3,94.9 L85.5,86 L69.6,64.3 L57.5,60.3 L57.5,73.1 Z" fill="#00F2E6"/>
  <path d="M42.5,26.9 L26.7,5.1 L14.5,14 L30.4,35.7 L42.5,39.7 L42.5,26.9 Z" fill="#00F2E6"/>
  <path d="M30.4,35.7 L4.8,27.4 L0.1,41.7 L25.7,50 L37.9,46.1 L30.4,35.7 Z" fill="#00B9F1"/>
  <path d="M62.1,53.9 L69.6,64.3 L95.2,72.6 L99.9,58.3 L74.3,50 L62.1,53.9 Z" fill="#00B9F1"/>
  <path d="M74.3,50 L99.9,41.7 L95.2,27.4 L69.6,35.7 L62.1,46.1 L74.3,50 Z" fill="#D63AFF"/>
  <path d="M25.7,50 L0.1,58.3 L4.8,72.6 L30.4,64.3 L37.9,53.9 L25.7,50 Z" fill="#D63AFF"/>
  <path d="M30.4,64.3 L14.5,86 L26.7,94.9 L42.5,73.1 L42.5,60.3 L30.4,64.3 Z" fill="#FB015B"/>
  <path d="M69.6,35.7 L85.5,14 L73.3,5.1 L57.5,26.9 L57.5,39.7 L69.6,35.7 Z" fill="#FB015B"/>
</g>'''

    if filename == "CUSTOM_RENDER":
        render_d = "M18.263.007c-3.121-.147-5.744 2.109-6.192 5.082-.018.138-.045.272-.067.405-.696 3.703-3.936 6.507-7.827 6.507-1.388 0-2.691-.356-3.825-.979a.2024.2024 0 0 0-.302.178V24H12v-8.999c0-1.656 1.338-3 2.987-3h2.988c3.382 0 6.103-2.817 5.97-6.244-.12-3.084-2.61-5.603-5.682-5.75"
        return make_badge_from_path(render_d, "#46E3B7" if is_dark else "#14B8A6", bg)

    if filename == "CUSTOM_RAILWAY":
        railway_d = "M.113 10.27A13.026 13.026 0 000 11.48h18.23c-.064-.125-.15-.237-.235-.347-3.117-4.027-4.793-3.677-7.19-3.78-.8-.034-1.34-.048-4.524-.048-1.704 0-3.555.005-5.358.01-.234.63-.459 1.24-.567 1.737h9.342v1.216H.113v.002zm18.26 2.426H.009c.02.326.05.645.094.961h16.955c.754 0 1.179-.429 1.315-.96zm-17.318 4.28s2.81 6.902 10.93 7.024c4.855 0 9.027-2.883 10.92-7.024H1.056zM11.988 0C7.5 0 3.593 2.466 1.531 6.108l4.75-.005v-.002c3.71 0 3.849.016 4.573.047l.448.016c1.563.052 3.485.22 4.996 1.364.82.621 2.007 1.99 2.712 2.965.654.902.842 1.94.396 2.934-.408.914-1.289 1.458-2.353 1.458H.391s.099.42.249.886h22.748A12.026 12.026 0 0024 12.005C24 5.377 18.621 0 11.988 0z"
        return make_badge_from_path(railway_d, fg, bg)

    if filename == "CUSTOM_HOSTINGER":
        hostinger_d = "M16.415 0v7.16l5.785 3.384V2.949L16.415 0ZM1.8 0v11.237h18.815L14.89 8.09l-7.457-.003V3.024L1.8 0Zm14.615 20.894v-5.019l-7.514-.005c.007.033-5.82-3.197-5.82-3.197l19.119.091V24l-5.785-3.106ZM1.8 13.551v7.343l5.633 2.949v-6.988L1.8 13.551Z"
        return make_badge_from_path(hostinger_d, "#673DE6", bg)

    if filename == "CUSTOM_SOCKETIO":
        socket_d = "M11.9362.0137a12.1694 12.1694 0 00-2.9748.378C4.2816 1.5547.5678 5.7944.0918 10.6012c-.59 4.5488 1.7079 9.2856 5.6437 11.6345 3.8608 2.4179 9.0926 2.3199 12.8734-.223 3.3969-2.206 5.5118-6.2277 5.3858-10.2845-.058-4.0159-2.31-7.9167-5.7588-9.9796C16.354.5876 14.1431.0047 11.9362.0137zm-.063 1.696c4.9448-.007 9.7886 3.8137 10.2815 8.9245.945 5.6597-3.7528 11.4125-9.4875 11.5795-5.4538.544-10.7245-4.0798-10.8795-9.5566-.407-4.4338 2.5159-8.8346 6.6977-10.2995a9.1126 9.1126 0 013.3878-.647zm5.0908 3.2248c-2.6869 2.0849-5.2598 4.3078-7.8886 6.4567 1.2029.017 2.4118.016 3.6208.01 1.41-2.165 2.8589-4.3008 4.2678-6.4667zm-5.6647 7.6536c-1.41 2.166-2.86 4.3088-4.2699 6.4737 2.693-2.0799 5.2548-4.3198 7.9017-6.4557a255.4132 255.4132 0 00-3.6318-.018z"
        return make_badge_from_path(socket_d, fg, bg)

    if filename == "CUSTOM_DRIZZLE":
        drizzle_d = "M5.353 11.823a1.036 1.036 0 0 0-.395-1.422 1.063 1.063 0 0 0-1.437.399L.138 16.702a1.035 1.035 0 0 0 .395 1.422 1.063 1.063 0 0 0 1.437-.398l3.383-5.903Zm11.216 0a1.036 1.036 0 0 0-.394-1.422 1.064 1.064 0 0 0-1.438.399l-3.382 5.902a1.036 1.036 0 0 0 .394 1.422c.506.283 1.15.104 1.438-.398l3.382-5.903Zm7.293-4.525a1.036 1.036 0 0 0-.395-1.422 1.062 1.062 0 0 0-1.437.399l-3.383 5.902a1.036 1.036 0 0 0 .395 1.422 1.063 1.063 0 0 0 1.437-.399l3.383-5.902Zm-11.219 0a1.035 1.035 0 0 0-.394-1.422 1.064 1.064 0 0 0-1.438.398l-3.382 5.903a1.036 1.036 0 0 0 .394 1.422c.506.282 1.15.104 1.438-.399l3.382-5.902Z"
        return make_badge_from_path(drizzle_d, "#C5F74F", bg)

    if filename == "CUSTOM_DNS":
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<circle cx="128" cy="128" r="68" fill="none" stroke="{fg}" stroke-width="8"/>
<ellipse cx="128" cy="128" rx="34" ry="68" fill="none" stroke="{fg}" stroke-width="8"/>
<line x1="60" y1="128" x2="196" y2="128" stroke="{fg}" stroke-width="8"/>
<line x1="72" y1="94" x2="184" y2="94" stroke="{fg}" stroke-width="7"/>
<line x1="72" y1="162" x2="184" y2="162" stroke="{fg}" stroke-width="7"/>
<line x1="128" y1="60" x2="128" y2="196" stroke="{fg}" stroke-width="8"/>'''

    if filename == "CUSTOM_MACOS":
        return f'''<rect width="256" height="256" rx="60" fill="{bg}"/>
<g transform="translate(48, 48)">
  <rect width="160" height="160" rx="36" fill="#D0D7DE"/>
  <path d="M 80 0 A 80 80 0 0 1 160 80 L 160 124 A 36 36 0 0 1 124 160 L 80 160 Z" fill="#90A4AE"/>
  <rect x="36" y="52" width="16" height="28" rx="8" fill="#1E293B"/>
  <rect x="108" y="52" width="16" height="28" rx="8" fill="#1E293B"/>
  <path d="M 80 40 L 80 96 L 96 96" fill="none" stroke="#1E293B" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 44 116 Q 80 148 116 116" fill="none" stroke="#1E293B" stroke-width="8" stroke-linecap="round"/>
</g>'''

    cache_path = os.path.join(CACHE_DIR, filename)
    if not os.path.exists(cache_path):
        url = f"https://raw.githubusercontent.com/tandpfun/skill-icons/main/icons/{filename}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        with open(cache_path, "wb") as f:
            f.write(data)

    with open(cache_path, "r", encoding="utf-8") as f:
        content = f.read()

    match = re.search(r'<svg[^>]*>(.*)</svg>', content, re.DOTALL)
    inner = match.group(1).strip() if match else content

    ids = re.findall(r'id=["\']([^"\']+)["\']', inner)
    for id_val in set(ids):
        new_id = f"{skill_id}_{id_val}"
        inner = inner.replace(f'id="{id_val}"', f'id="{new_id}"')
        inner = inner.replace(f'id=\'{id_val}\'', f'id=\'{new_id}\'')
        inner = inner.replace(f'url(#{id_val})', f'url(#{new_id})')
        inner = inner.replace(f'url(\'#{id_val}\')', f'url(\'#{new_id}\')')
        inner = inner.replace(f'url("#{id_val}")', f'url("#{new_id}")')
        inner = inner.replace(f'href="#{id_val}"', f'href="#{new_id}"')

    return inner

def build_skill_border(skill_id, is_pri, is_dark):
    """Static gold border and a narrow, offset top-left to bottom-right shine."""
    if not is_pri:
        card_border = "#3C352E" if is_dark else "#D8CDBE"
        return f'<rect x="-29" y="-29" width="58" height="58" rx="14" fill="none" stroke="{card_border}" stroke-width="1.3"/>'

    # Deterministic pseudo-random schedules work in script-free GitHub SVG images.
    seed = 2166136261
    for char in skill_id:
        seed = ((seed ^ ord(char)) * 16777619) & 0xffffffff

    def rand():
        nonlocal seed
        seed = (seed * 1664525 + 1013904223) & 0xffffffff
        return seed

    phase = rand() % 5000
    intervals = [2000 + rand() % 3001 for _ in range(24)]
    total = sum(intervals)
    times, values, alpha = [0], ["-42 -68"], ["0"]
    t = 0
    for interval in intervals:
        times.extend([t + 100, t + 1050, t + 1150, t + interval - 1, t + interval])
        values.extend(["-34.695652 -56.173913", "34.695652 56.173913", "42 68", "42 68", "-42 -68"])
        alpha.extend(["1", "1", "0", "0", "0"])
        t += interval

    keys = ";".join(f"{x / total:.8f}" for x in times)
    shifts = ";".join(values)
    opacity = ";".join(alpha)
    duration = f"{total / 1000:.3f}"
    begin = f"{-phase / 1000:.3f}"
    base_color = "#E7D3B2" if is_dark else "#754617"
    mid = "#FFE2AF" if is_dark else "#9B5A1C"
    shine = "#FFFFFF" if is_dark else "#38200D"
    gid = f"shimmer_{skill_id}" + ("" if is_dark else "L")
    return f'<rect x="-29" y="-29" width="58" height="58" rx="14" fill="none" stroke="{base_color}" stroke-width="2.1"/><defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="-25" y1="-40" x2="25" y2="40" gradientTransform="translate(-42 -68)"><stop offset="0" stop-color="{mid}" stop-opacity="0"/><stop offset="0.34" stop-color="{mid}" stop-opacity="0"/><stop offset="0.44" stop-color="{mid}" stop-opacity="0.85"/><stop offset="0.50" stop-color="{shine}" stop-opacity="1"/><stop offset="0.56" stop-color="{mid}" stop-opacity="0.85"/><stop offset="0.66" stop-color="{mid}" stop-opacity="0"/><stop offset="1" stop-color="{mid}" stop-opacity="0"/><animateTransform attributeName="gradientTransform" type="translate" values="{shifts}" keyTimes="{keys}" dur="{duration}s" begin="{begin}s" repeatCount="indefinite" calcMode="linear"/></linearGradient></defs><rect x="-29" y="-29" width="58" height="58" rx="14" fill="none" stroke="url(#{gid})" stroke-width="2.5" opacity="0"><animate attributeName="opacity" values="{opacity}" keyTimes="{keys}" dur="{duration}s" begin="{begin}s" repeatCount="indefinite" calcMode="linear"/></rect>'


def signal_keyframes(suffix):
    """Launch at full speed, brake to a stop, and merge with the terminal."""
    frames = [f"      @keyframes signalFlight{suffix} {{"]
    for t in range(0,59,2):
        u = t / 58
        x = 145 + 935 * (2*u-u*u)
        op = 0 if t == 0 else 1
        frames.append(f"        {t}% {{ transform: translateX({x:.2f}px); opacity: {op:.3f}; }}")
    frames.extend([
        "        62% { transform: translateX(1080px); opacity: 1; }",
        "        68% { transform: translateX(1080px); opacity: 1; }",
        "        72%, 100% { transform: translateX(1080px); opacity: 0; }",
        "      }",
        f"      @keyframes flameLength{suffix} {{",
        "        0% { transform: scaleX(2.40); opacity: 1; }",
        "        58%, 62% { transform: scaleX(1); opacity: 1; }",
        "        68% { transform: scaleX(1); opacity: 0; }",
        "        72%, 100% { transform: scaleX(1); opacity: 0; }",
        "      }",
        f"      @keyframes signalMerge{suffix} {{",
        "        0%, 58% { transform: scale(1); }",
        "        62% { transform: scale(1.55); }",
        "        67% { transform: scale(.72); }",
        "        72%, 100% { transform: scale(.45); }",
        "      }",
        f"      @keyframes terminalPulse{suffix} {{",
        "        0%, 57% { transform: scale(.65); opacity: 0; }",
        "        62% { transform: scale(1); opacity: .95; }",
        "        68% { transform: scale(1.8); opacity: .48; }",
        "        74%, 100% { transform: scale(2.2); opacity: 0; }",
        "      }",
    ])
    return "\n".join(frames)


def build_signal_exhaust(lane, is_dark):
    """Soft velocity-dependent wake with an always-present tapered 28-unit flame during flight."""
    import math
    suffix = "" if is_dark else "L"
    accent = "#F8BA6A" if is_dark else "#9B5A1C"
    core = "#FFF9ED" if is_dark else "#FFF1CD"
    duration = [7,8.5,7.6,8.8,8,7.8][lane-1]
    delay = [0,1.8,3.5,.8,2.6,4.2][lane-1]

    def anim(name, age=0):
        return f"opacity:0; animation:{name}{suffix} {duration:.1f}s linear {delay+age:.3f}s infinite"

    def effect(name):
        return f"animation:{name}{suffix} {duration:.1f}s linear {delay:.3f}s infinite"

    parts = ["    <!-- Velocity-dependent exhaust wake -->", "    <g>"]
    for j in range(15,0,-1):
        life = j/16
        age = j*.011
        alpha = .43*(1-life)**1.65
        rx = 5.6*(1-life)+1.5
        ry = 1.1+1.6*(1-life)
        dy = math.sin(j*2.15)*.65*life
        parts.append(f'      <g style="{anim("signalFlight",age)}"><ellipse cx="{-4-life*3:.2f}" cy="{dy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{accent}" opacity="{alpha:.3f}"><animate attributeName="ry" values="{ry:.2f};{ry*.85:.2f};{ry*1.08:.2f};{ry:.2f}" dur="{.23+j*.013:.3f}s" begin="{-j*.041:.3f}s" repeatCount="indefinite"/></ellipse></g>')
    parts.append(f'''      <g style="{anim("signalFlight")}">
        <defs><linearGradient id="minimumFlame{suffix}{lane}" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0" stop-color="{accent}" stop-opacity="0.15"/><stop offset=".60" stop-color="{accent}" stop-opacity=".75"/><stop offset="1" stop-color="{core}"/></linearGradient></defs>
        <g style="{effect("flameLength")}"><path d="M -28 0 Q -12 -1.8 -2 -3 Q 1 0 -2 3 Q -12 1.8 -28 0 Z" fill="url(#minimumFlame{suffix}{lane})"/><path d="M -20 0 L -2 -1.1 Q 0 0 -2 1.1 Z" fill="{core}" opacity=".65"/></g>
        <g style="{effect("signalMerge")}"><ellipse cx="-2" cy="0" rx="10" ry="6" fill="url(#flareGrad{suffix})" opacity=".55"/><circle cx="0" cy="0" r="3.6" fill="{core}" filter="url(#laserGlow{suffix})"/><circle cx="0" cy="0" r="2.5" fill="{core}"/></g>
      </g>
      <g transform="translate(1080,0)"><g style="{anim("terminalPulse")}"><circle r="7" fill="none" stroke="{accent}" stroke-width="1.5"/><circle r="3" fill="{core}"/></g></g>
    </g>''')
    return "\n".join(parts)


def build_toolchain(is_dark=True):
    theme_suffix = "" if is_dark else "L"
    p = palette(is_dark)
    bg_vignette = p["bg"]
    bg_vignette_outer = p["bg"]
    border_col = p["line"]
    track_col = "#302B26" if is_dark else "#E2D9CC"
    track_term = "#716254" if is_dark else "#A99A89"
    hdr_sub = "#A89A89" if is_dark else "#746557"
    lane_txt = "#D8D0C3" if is_dark else "#332B25"
    label_txt = "#F0E9DD" if is_dark else "#1F2328"
    accent = "#F8BA6A" if is_dark else "#9B5A1C"
    hdr_title_color = p["fg"]

    rocket_path = os.path.join(os.path.dirname(__file__), "..", "assets", "skills", "rocket.png")
    with open(rocket_path, "rb") as f:
        rocket_b64 = base64.b64encode(f.read()).decode("utf-8")

    svg_parts = []
    # 1120 x 880 canvas: High-impact scale, 125px row pitch, 66px safe right border
    svg_parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1120 880" width="100%" height="100%">
  <defs>
    <radialGradient id="bgVignette{theme_suffix}" cx="50%" cy="50%" r="75%">
      <stop offset="0%" stop-color="{bg_vignette}"/>
      <stop offset="100%" stop-color="{bg_vignette_outer}"/>
    </radialGradient>

    <radialGradient id="flareGrad{theme_suffix}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="1"/>
      <stop offset="40%" stop-color="{accent}" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.0"/>
    </radialGradient>

    <filter id="laserGlow{theme_suffix}" x="-200%" y="-400%" width="500%" height="900%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b1"/>
      <feGaussianBlur in="SourceGraphic" stdDeviation="10" result="b2"/>
      <feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>

    <style>
      .mono{theme_suffix} {{ font-family: {SANS}; }}
      .label{theme_suffix} {{ font-family: {SANS}; font-weight: 600; }}

{signal_keyframes(theme_suffix)}

    </style>
  </defs>

  <!-- Background -->
  <rect x="0.6" y="0.6" width="1118.8" height="878.8" rx="14" fill="{p['bg']}"/>
  <rect x="0.6" y="0.6" width="1118.8" height="878.8" rx="14" fill="none" stroke="{border_col}" stroke-width="1.2"/>''')

    if is_dark:
        svg_parts.append('''  <!-- Star field -->
  <g fill="#FFFFFF" opacity="0.35">
    <circle cx="82" cy="44" r="0.8"/><circle cx="220" cy="28" r="1"/><circle cx="410" cy="52" r="0.7"/>
    <circle cx="660" cy="30" r="0.9"/><circle cx="940" cy="45" r="0.7"/>
    <circle cx="135" cy="830" r="0.8"/><circle cx="490" cy="845" r="0.7"/><circle cx="880" cy="835" r="1"/>
    <circle cx="1060" cy="820" r="0.8"/><circle cx="35" cy="440" r="0.7"/><circle cx="1085" cy="450" r="0.9"/>
  </g>''')

    svg_parts.append(f'''  <!-- Left orbital arc trajectory -->
  <path d="M 125 830 C -20 620 -20 200 125 50" fill="none" stroke="{accent}" stroke-width="1.4" opacity="0.2"/>
  <g transform="translate(62, 450)">
    <circle cx="0" cy="0" r="6" fill="url(#flareGrad{theme_suffix})" opacity="0.9"/>
    <circle cx="0" cy="0" r="3.5" fill="{accent}"/>
    <line x1="-16" y1="0" x2="16" y2="0" stroke="{accent}" stroke-width="1.4" opacity="0.6"/>
    <line x1="0" y1="-16" x2="0" y2="16" stroke="{accent}" stroke-width="1.4" opacity="0.6"/>
  </g>

{header("ENGINEERING STACK", "TOOLS ACROSS THE SOFTWARE DELIVERY PATH", p)}''')

    # Build lanes 1 to 6
    for lane_idx in range(1, 7):
        lane_y = LANE_Y[lane_idx]
        num_str, line1, line2 = LANE_LABELS[lane_idx]
        lane_skills = [s for s in SKILLS if s[0] == lane_idx]

        label_markup = f'<text class="mono{theme_suffix}" x="0" y="{ -5 if line2 else 5}" font-size="14" font-weight="600" fill="{lane_txt}">{line1}</text>'
        if line2:
            label_markup += f'<text class="mono{theme_suffix}" x="0" y="13" font-size="14" font-weight="600" fill="{lane_txt}">{line2}</text>'

        svg_parts.append(f'''
  <!-- ════════════════════════════════════════
       LANE {num_str} — {line1} {line2}  (Y={lane_y})
       ════════════════════════════════════════ -->
  <g transform="translate(0, {lane_y})">
    <line x1="145" y1="0" x2="1055" y2="0" stroke="{track_col}" stroke-width="2.2"/>
    <line x1="1055" y1="0" x2="1075" y2="0" stroke="{track_col}" stroke-width="1.8" stroke-dasharray="3,3"/>
    <circle cx="1080" cy="0" r="5" fill="none" stroke="{track_term}" stroke-width="1.8"/>
    <circle cx="1080" cy="0" r="2" fill="{track_term}"/>

{build_signal_exhaust(lane_idx, is_dark)}

    <!-- Lane label -->
    <g transform="translate(36, 0)">
      {label_markup}
    </g>''')

        # Skills in this lane
        for skill in lane_skills:
            _, col_idx, skill_id, label, is_pri, icon_dark, icon_light = skill
            icon_file = icon_dark if is_dark else icon_light
            inner_svg = get_icon_svg(skill_id, icon_file, is_dark)
            cx = COL_X[col_idx]

            # 58x58 cards in 1120px canvas
            w, h = 58, 58
            x_off, y_off = -w // 2, -h // 2
            border_radius = 14

            border_elem = build_skill_border(skill_id, is_pri, is_dark)

            # Format label
            if "\n" in label:
                lines = label.split("\n")
                label_markup = f'<text class="label{theme_suffix}" x="0" y="48" font-size="14" fill="{label_txt}" text-anchor="middle">{lines[0]}</text><text class="label{theme_suffix}" x="0" y="64" font-size="14" fill="{label_txt}" text-anchor="middle">{lines[1]}</text>'
            else:
                label_markup = f'<text class="label{theme_suffix}" x="0" y="48" font-size="14" fill="{label_txt}" text-anchor="middle">{label}</text>'

            svg_parts.append(f'''
    <!-- {label.replace(chr(10), " ")} (Col {col_idx+1}: {cx}) -->
    <g transform="translate({cx}, 0)">
      <svg x="{x_off}" y="{y_off}" width="{w}" height="{h}" viewBox="0 0 256 256">
        {inner_svg}
      </svg>
      {border_elem}
      {label_markup}
    </g>''')

        # Rocket placement in Lane 01 (at x=980)
        if lane_idx == 1:
            svg_parts.append(f'''
    <!-- Spacecraft (rocket) -->
    <g transform="translate(980, 0)">
      <image href="data:image/png;base64,{rocket_b64}" x="-37" y="-16" width="74" height="32"/>
    </g>''')

        svg_parts.append('  </g>')

    svg_parts.append('</svg>\n')
    return "\n".join(svg_parts)

if __name__ == "__main__":
    dark_svg = build_toolchain(is_dark=True)
    light_svg = build_toolchain(is_dark=False)

    try:
        ET.fromstring(dark_svg)
        print("dark_svg is VALID XML!")
    except Exception as e:
        print("dark_svg XML ERROR:", e)
        exit(1)

    try:
        ET.fromstring(light_svg)
        print("light_svg is VALID XML!")
    except Exception as e:
        print("light_svg XML ERROR:", e)
        exit(1)

    out_dark = os.path.join(os.path.dirname(__file__), "..", "assets", "skills", "toolchain-dark.svg")
    out_light = os.path.join(os.path.dirname(__file__), "..", "assets", "skills", "toolchain-light.svg")

    with open(out_dark, "w", encoding="utf-8") as f:
        f.write(dark_svg)
    print(f"Generated {out_dark} ({len(dark_svg)} bytes)")

    with open(out_light, "w", encoding="utf-8") as f:
        f.write(light_svg)
    print(f"Generated {out_light} ({len(light_svg)} bytes)")
