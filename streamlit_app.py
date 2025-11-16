import streamlit as st
import base64
import os
from pathlib import Path

# load image assets as base64 so the HTML component can embed them
base = Path(__file__).parent
boy_walking_path = base / "boy_walking.png"
girl_walking_path = base / "girl_walking.png"
boy_hug_path = base / "boy_hug.png"
girl_hug_path = base / "girl_hug.png"

def _b64(path: Path) -> str:
	try:
		with open(path, "rb") as f:
			return base64.b64encode(f.read()).decode("ascii")
	except Exception:
		return ""

boy_walking_b64 = _b64(boy_walking_path)
girl_walking_b64 = _b64(girl_walking_path)
boy_hug_b64 = _b64(boy_hug_path)
girl_hug_b64 = _b64(girl_hug_path)

st.set_page_config(page_title="Cute Pomodoro", page_icon=":tomato:", layout="centered")

st.title("Pomodoro Timer For You to Study")

st.markdown(
	"""
A small and simple Pomodoro timer. Just a little push/motivation for you. Padi da parama!
"""
)

# Sidebar controls
st.sidebar.header("Timer settings")
work_min = st.sidebar.number_input("Study time", min_value=1, max_value=120, value=25)
short_min = st.sidebar.number_input("Short break minutes", min_value=1, max_value=60, value=5)
long_min = st.sidebar.number_input("Long break minutes", min_value=1, max_value=60, value=15)
cycles = st.sidebar.number_input("Rounds before long break", min_value=2, max_value=10, value=4)
color = st.sidebar.color_picker("Accent color", value="#FF6B6B")

st.sidebar.markdown("---")
st.sidebar.markdown("Built with ❤️ — Godhu for momos")

# Store current values to pass to HTML (no rerun needed)

html = f"""
<!doctype html>
<html>
	<head>
		<meta charset="utf-8" />
		<meta name="viewport" content="width=device-width, initial-scale=1" />
		<style>
			:root {{ --accent: {color}; }}
			body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; display:flex; align-items:center; justify-content:center; height:100%; margin:0; }}
			.card {{ background: linear-gradient(180deg, #fff, #fffaf0); border-radius:18px; box-shadow:0 6px 24px rgba(14,20,40,0.12); padding:18px; width:100%; max-width:500px; text-align:center; box-sizing: border-box; }}
			.title {{ font-size:18px; margin-bottom:6px; }}
			.mode {{ color: #666; font-size:13px; margin-bottom:12px; }}
			.ring {{ width:200px; height:200px; border-radius:50%; background:conic-gradient(var(--accent) 0deg, #eee 0deg); display:inline-grid; place-items:center; margin:0 auto 8px; }}
			.time {{ font-size:34px; font-weight:700; color:#222; }}
			.controls {{ display:flex; gap:10px; justify-content:center; margin-top:12px; flex-wrap: wrap; }}
			button {{ background:var(--accent); border:none; color:#fff; padding:10px 12px; border-radius:10px; cursor:pointer; font-weight:600; transition: transform 120ms ease, box-shadow 120ms ease; box-shadow: 0 6px 16px rgba(14,20,40,0.08); white-space: nowrap; }}
			button.secondary {{ background:#f0f0f0; color:#222; box-shadow:none; }}
			button:hover {{ transform: translateY(-3px); box-shadow: 0 10px 22px rgba(14,20,40,0.12); }}
			button:active {{ transform: translateY(0) scale(0.98); }}
			.small {{ font-size:13px; color:#444; margin-top:8px; }}
			
			.control-panel {{ display: flex; flex-direction: column; gap: 10px; margin-top: 12px; width: 100%; box-sizing: border-box; }}

			/* progress track and characters */
			.track-wrap {{ width:100%; display:flex; justify-content:center; margin-top:12px; }}
			.track {{ position:relative; width:320px; height:56px; background:#f3f3f3; border-radius:28px; box-shadow: inset 0 2px 6px rgba(0,0,0,0.04); }}
			.track-fill {{ position:absolute; left:0; top:0; width:0%; height:100%; border-radius:28px; pointer-events:none; background: linear-gradient(90deg, var(--accent) 0%, rgba(255,255,255,0) 100%); z-index:1; }}
			.track-fill-right {{ position:absolute; right:0; top:0; width:0%; height:100%; border-radius:28px; pointer-events:none; background: linear-gradient(270deg, var(--accent) 0%, rgba(255,255,255,0) 100%); z-index:1; }}
			.char {{ position:absolute; top:50%; transform:translateY(-50%); width:56px; height:56px; will-change:transform; transition:transform 220ms linear; }}
			.char.left {{ left:8px; transform-origin:left center; }}
			.char.right {{ right:8px; transform-origin:right center; }}

					.char img {{ width:56px; height:56px; display:block; user-select:none; pointer-events:none; transition: transform 220ms linear; }}
					.char.walking img {{ animation: bob 0.6s ease-in-out infinite; }}

					@keyframes bob {{
						0% {{ transform: translateY(0px); }}
						50% {{ transform: translateY(-6px); }}
						100% {{ transform: translateY(0px); }}
					}}

			/* pixel-style characters (simple blocky SVG wrappers) */
			.hearts {{ position:absolute; left:50%; top:8px; transform:translateX(-50%); pointer-events:none; display:none; gap:6px; z-index:3; }}
			.heart {{ width:18px; height:18px; opacity:0; transform:translateY(0); animation:rise 1.6s infinite; }}
			.heart:nth-child(1) {{ animation-delay:0s; left:-10px; }}
			.heart:nth-child(2) {{ animation-delay:0.3s; }}
			.heart:nth-child(3) {{ animation-delay:0.6s; left:10px; }}

			@keyframes rise {{
				0% {{ opacity:0; transform: translateY(0) scale(0.8); }}
				10% {{ opacity:1; transform: translateY(-6px) scale(1); }}
				70% {{ opacity:0.9; transform: translateY(-28px) scale(1.05); }}
				100% {{ opacity:0; transform: translateY(-44px) scale(0.8); }}
			}}

			.celebrate .hearts {{ display:flex; }}
			.break .hearts {{ display:flex; }}

			/* log */
			details.session-log {{ width:100%; text-align:left; margin-top:12px; }}
			details.session-log summary {{ cursor:pointer; font-weight:600; padding:8px 10px; border-radius:8px; background:#fff; box-shadow:0 4px 12px rgba(0,0,0,0.04); }}
			.log-body {{ padding:8px 10px; font-size:13px; color:#333; background:linear-gradient(180deg,#fff,#fff); border-radius:8px; margin-top:8px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.6); }}
			.break .hearts {{ display:flex; }}
		</style>
	</head>
	<body>
		<div class="card" id="card">
			<div class="title">🍅 Pomodoro Timer </div>
			<div class="mode" id="modeText">Study</div>
			<div class="ring" id="ring">
				<div>
					<div class="time" id="time">25:00</div>
				</div>
			</div>

			<div class="track-wrap">
				<div class="track" id="track">
					<div class="track-fill" id="trackFill"></div>
					<div class="track-fill-right" id="trackFillRight"></div>

										<!-- left character (girl) -->
										<div class="char left" id="girl">
											<img src="data:image/png;base64,{girl_walking_b64}" id="girlImg" width="56" height="56" alt="girl" />
										</div>

										<!-- right character (boy) -->
										<div class="char right" id="boy">
											<img src="data:image/png;base64,{boy_walking_b64}" id="boyImg" width="56" height="56" alt="boy" />
										</div>

					<!-- hearts overlay shown on celebration -->
					<div class="hearts" id="hearts">
						<svg class="heart" viewBox="0 0 32 29" xmlns="http://www.w3.org/2000/svg"><path fill="#ff6b6b" d="M23.6 0c-2.7 0-4.8 1.7-5.6 3.9C17.2 1.7 15.1 0 12.4 0 7.4 0 3.8 3.6 3.8 8.6c0 5 6.2 9.6 12.7 14.3l.9.6.9-.6C22 18.2 28.2 13.6 28.2 8.6 28.2 3.6 24.6 0 19.6 0z"/></svg>
						<svg class="heart" viewBox="0 0 32 29" xmlns="http://www.w3.org/2000/svg"><path fill="#ff9f9f" d="M23.6 0c-2.7 0-4.8 1.7-5.6 3.9C17.2 1.7 15.1 0 12.4 0 7.4 0 3.8 3.6 3.8 8.6c0 5 6.2 9.6 12.7 14.3l.9.6.9-.6C22 18.2 28.2 13.6 28.2 8.6 28.2 3.6 24.6 0 19.6 0z"/></svg>
						<svg class="heart" viewBox="0 0 32 29" xmlns="http://www.w3.org/2000/svg"><path fill="#ff6b6b" d="M23.6 0c-2.7 0-4.8 1.7-5.6 3.9C17.2 1.7 15.1 0 12.4 0 7.4 0 3.8 3.6 3.8 8.6c0 5 6.2 9.6 12.7 14.3l.9.6.9-.6C22 18.2 28.2 13.6 28.2 8.6 28.2 3.6 24.6 0 19.6 0z"/></svg>
					</div>

				</div>
			</div>

				<div class="control-panel">
				<div class="controls">
					<button id="start">Start</button>
					<button id="pause" class="secondary">Pause</button>
					<button id="reset" class="secondary">Reset</button>
				</div>

				<div style="font-size:11px; color:#555; display:flex; gap:10px; align-items:center; justify-content:center; flex-wrap: wrap; padding: 0 10px;">
					<label style="display:flex; gap:4px; align-items:center; white-space:nowrap;"><input type="checkbox" id="autoAdvance"> Auto</label>
					<label style="display:flex; gap:4px; align-items:center; white-space:nowrap;">Delay: <input id="advanceDelay" type="number" min="1" value="3" style="width:40px; padding:4px; border-radius:6px; border:1px solid #ddd;"/></label>
					<label style="display:flex; gap:4px; align-items:center; white-space:nowrap;"><input type="checkbox" id="notifyToggle"> Notify</label>
				</div>
			</div>
			<div class="small">Rounds completed: <span id="rounds">0</span> / {cycles}</div>

			<!-- Collapsible session log -->
			<details class="session-log">
				<summary>Session Log ▾</summary>
				<div class="log-body" id="logBody">
					<div>Study sessions: <span id="logStudy">0</span></div>
					<div>Short breaks: <span id="logShort">0</span></div>
					<div>Long breaks: <span id="logLong">0</span></div>
					<div style="margin-top:8px; display:flex; gap:8px;"><button id="clearLog" class="secondary">Clear</button></div>
				</div>
			</details>
		</div>

		<audio id="ding">
			<source src="data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQAAAAA=" type="audio/wav">
		</audio>

		<script>
			// durations in seconds (injected from Streamlit)
			const workSec = {work_min} * 60;
			const shortSec = {short_min} * 60;
			const longSec = {long_min} * 60;
			const roundsBeforeLong = {cycles};

			let mode = 'work'; // work / short / long
			let durations = {{ work: workSec, short: shortSec, long: longSec }};
			let remaining = durations.work;
			let running = false;
			let interval = null;
			let rounds = 0;
			let celebrate = false; // when timer ends we show hearts until reset

			const timeEl = document.getElementById('time');
			const modeEl = document.getElementById('modeText');
			const ring = document.getElementById('ring');
			const roundsEl = document.getElementById('rounds');
			const ding = document.getElementById('ding');
			const boy = document.getElementById('boy');
			const girl = document.getElementById('girl');
			const track = document.getElementById('track');
			const hearts = document.getElementById('hearts');
					const card = document.getElementById('card');
					const prefsKey = 'pomodoro_prefs_v1';
					const boyImg = document.getElementById('boyImg');
					const girlImg = document.getElementById('girlImg');

					// UI controls inside the component
					const autoAdvanceEl = document.getElementById('autoAdvance');
					const advanceDelayEl = document.getElementById('advanceDelay');
					const notifyToggleEl = document.getElementById('notifyToggle');

				// load saved preferences from localStorage (if any)
				function loadPrefs() {{
					try {{
						const p = JSON.parse(localStorage.getItem(prefsKey) || '{{}}');
						if (p) {{
							// Preserve sidebar values; only load non-duration prefs
							if (p.color) document.documentElement.style.setProperty('--accent', p.color);
							if (typeof p.autoAdvance !== 'undefined') autoAdvanceEl.checked = !!p.autoAdvance;
							if (p.advanceDelay) advanceDelayEl.value = p.advanceDelay;
							if (typeof p.notifications !== 'undefined') notifyToggleEl.checked = !!p.notifications;
						}}
					}} catch(e) {{ console.warn('loadPrefs', e); }}
				}}					function savePrefs() {{
						try {{
							const p = {{
								work_min: Math.round(durations.work / 60),
								short_min: Math.round(durations.short / 60),
								long_min: Math.round(durations.long / 60),
								color: getComputedStyle(document.documentElement).getPropertyValue('--accent').trim(),
								autoAdvance: !!autoAdvanceEl.checked,
								advanceDelay: Number(advanceDelayEl.value) || 3,
								notifications: !!notifyToggleEl.checked
							}};
							localStorage.setItem(prefsKey, JSON.stringify(p));
						}} catch(e) {{ console.warn('savePrefs', e); }}
					}}

					// wire preference changes
					autoAdvanceEl.addEventListener('change', () => {{ savePrefs(); }});
					advanceDelayEl.addEventListener('change', () => {{ savePrefs(); }});
					notifyToggleEl.addEventListener('change', () => {{
						savePrefs();
						try {{ if (notifyToggleEl.checked && "Notification" in window && Notification.permission !== 'granted') {{ Notification.requestPermission().then(()=>{{}}).catch(()=>{{}}); }} }} catch(e){{}}
					}});

					// call loadPrefs early
					loadPrefs();

					// session log (persisted separately)
					const logKey = 'pomodoro_log_v1';
					let studyCount = 0, shortCount = 0, longCount = 0;

					function loadLog() {{
						try {{
							const l = JSON.parse(localStorage.getItem(logKey) || '{{}}');
							if (l) {{
								studyCount = l.study || 0;
								shortCount = l.short || 0;
								longCount = l.long || 0;
							}}
						}} catch(e) {{ console.warn('loadLog', e); }}
						updateLogUI();
					}}

					function saveLog() {{
						try {{
							localStorage.setItem(logKey, JSON.stringify({{ study: studyCount, short: shortCount, long: longCount }}));
						}} catch(e) {{ console.warn('saveLog', e); }}
					}}

					function updateLogUI() {{
						document.getElementById('logStudy').textContent = studyCount;
						document.getElementById('logShort').textContent = shortCount;
						document.getElementById('logLong').textContent = longCount;
					}}

					// wire clear button
					try {{
						document.getElementById('clearLog').addEventListener('click', () => {{
							studyCount = shortCount = longCount = 0;
							saveLog();
							updateLogUI();
						}});
					}} catch(e) {{}}

					loadLog();

			function formatTime(s) {{
				const m = Math.floor(s/60).toString().padStart(2,'0');
				const sec = Math.floor(s%60).toString().padStart(2,'0');
				return `${{m}}:${{sec}}`;
			}}

			function updateUI() {{
				timeEl.textContent = formatTime(remaining);
				// show a different label when we're celebrating a break vs a work completion
				if (celebrate) {{
					if (mode === 'work') {{
						modeEl.textContent = 'Complete!';
					}} else {{
						modeEl.textContent = 'Break Period';
					}}
				}} else {{
					modeEl.textContent = (mode.charAt(0).toUpperCase() + mode.slice(1));
				}}
				roundsEl.textContent = rounds;

				// ring progress
				const total = durations[mode];
				const ratio = total > 0 ? (total - remaining) / total : 0;
				// If we're in a break celebration, freeze visuals (ring + track + characters)
				const inBreakStatic = (mode !== 'work' && celebrate);
				const pct = inBreakStatic ? 360 : Math.max(0, Math.min(1, ratio)) * 360;
				ring.style.background = `conic-gradient(var(--accent) ${{pct}}deg, #eee ${{pct}}deg)`;

				// update track fill on both sides (freeze at full during break celebration)
				const fillPercent = inBreakStatic ? 100 : Math.max(0, Math.min(1, ratio)) * 100;
				document.getElementById('trackFill').style.width = fillPercent + '%';
				document.getElementById('trackFillRight').style.width = fillPercent + '%';

				// move characters toward center
				const trackRect = track.getBoundingClientRect();
				const charW = boy.getBoundingClientRect().width;
				const maxShift = (trackRect.width / 2) - (charW / 2) - 8; // padding
				// cap shift to leave a small gap (two frames apart)
				// bring them one frame closer than before (smaller gap)
				const maxShiftCapped = maxShift - 8; 
				// if we're in a break celebration, lock the characters at the center hug position
				const shift = (mode !== 'work' && celebrate) ? maxShiftCapped : Math.max(0, Math.min(1, ratio)) * maxShiftCapped;

					if (celebrate) {{
							// use hug images instead of walking
							boyImg.src = "data:image/png;base64,{boy_hug_b64}";
							girlImg.src = "data:image/png;base64,{girl_hug_b64}";
							boy.style.transform = `translate(${{-shift}}px, -50%)`;
							girl.style.transform = `translate(${{shift}}px, -50%)`;
							card.classList.add('celebrate');
							// If we're celebrating a break, keep the hug/heart visuals static
							if (mode === 'work') {{
								card.classList.remove('break');
								// keep hearts animating for work-complete celebration
								Array.from(hearts.querySelectorAll('.heart')).forEach(h => h.style.animationPlayState = 'running');
							}} else {{
								card.classList.add('break');
								// during a break, keep the characters/track/ring static but let hearts animate
								Array.from(hearts.querySelectorAll('.heart')).forEach(h => h.style.animationPlayState = 'running');
							}}
						}} else {{
							// use walking images
							boyImg.src = "data:image/png;base64,{boy_walking_b64}";
							girlImg.src = "data:image/png;base64,{girl_walking_b64}";
							boy.style.transform = `translate(${{-shift}}px, -50%)`;
							girl.style.transform = `translate(${{shift}}px, -50%)`;
							card.classList.remove('celebrate','break');
							// ensure hearts animations are running when not celebrating
							Array.from(hearts.querySelectorAll('.heart')).forEach(h => h.style.animationPlayState = 'running');
						}}
			}}

			let autoAdvanceTimer = null;
			function showDesktopNotification(title, body) {{
				try {{
					if (notifyToggleEl.checked && "Notification" in window && Notification.permission === 'granted') {{
						new Notification(title, {{ body }});
					}}
				}} catch(e) {{ console.warn(e); }}
			}}

			function scheduleAutoAdvance() {{
				if (autoAdvanceTimer) {{ clearTimeout(autoAdvanceTimer); autoAdvanceTimer = null; }}
				if (!autoAdvanceEl.checked) return;
				const delay = Math.max(1, Number(advanceDelayEl.value) || 3) * 1000;
				autoAdvanceTimer = setTimeout(() => {{
					// determine the next mode
					let nextMode;
					if (mode === 'work') {{
						if (rounds % roundsBeforeLong === 0) {{ nextMode = 'long'; }} else {{ nextMode = 'short'; }}
					}} else {{
						nextMode = 'work';
					}}
					mode = nextMode;
					remaining = durations[mode];
					// if advancing to work, clear celebration; if advancing to a break, keep hearts visible until work starts
					if (mode === 'work') {{
						celebrate = false;
					}} else {{
						celebrate = true;
					}}
					running = true;
					updateUI();
					ding.play().catch(()=>{{}});
				}}, delay);
			}}

			function tick() {{
				if (!running) return;
				remaining -= 1;
				if (remaining <= 0) {{
					remaining = 0;
					ding.play().catch(()=>{{}});
					// increment counters based on finished mode
					if (mode === 'work') {{
						rounds += 1;
						studyCount += 1;
					}} else if (mode === 'short') {{
						shortCount += 1;
					}} else if (mode === 'long') {{
						longCount += 1;
					}}
					// persist and update log UI
					saveLog();
					updateLogUI();
					// show celebration and pause (until auto-advance or reset)
					celebrate = true;
					running = false;
					// show notification and schedule auto-advance if enabled
					showDesktopNotification('Pomodoro complete!', mode === 'work' ? 'Well done — time for a break!' : 'Break finished — back to work!');
					scheduleAutoAdvance();
				}}
				updateUI();
			}}

			document.getElementById('start').onclick = () => {{
				if (celebrate) return; // require reset to start a new cycle per user request
				if (!running) {{
					running = true;
					if (!interval) interval = setInterval(tick, 1000);
				}}
				savePrefs();
			}};
			document.getElementById('pause').onclick = () => {{
				if (celebrate) return;
				running = false;
			}};
			document.getElementById('reset').onclick = () => {{
				running = false;
				celebrate = false;
				if (autoAdvanceTimer) {{ clearTimeout(autoAdvanceTimer); autoAdvanceTimer = null; }}
				mode = 'work';
				durations = {{ work: workSec, short: shortSec, long: longSec }}; // refresh in case user changed inputs
				// if there are saved prefs, apply them
				try {{ const p = JSON.parse(localStorage.getItem(prefsKey) || '{{}}'); if (p && p.work_min) durations.work = p.work_min*60; if (p && p.short_min) durations.short = p.short_min*60; if (p && p.long_min) durations.long = p.long_min*60; }} catch(e){{}}
				remaining = durations.work;
				rounds = 0;
				updateUI();
			}};

			// Periodically check for Streamlit value changes (every 500ms while idle)
			const streamlitValues = {{
				work: {work_min} * 60,
				short: {short_min} * 60,
				long: {long_min} * 60
			}};
			
			setInterval(() => {{
				const currentValues = {{
					work: {work_min} * 60,
					short: {short_min} * 60,
					long: {long_min} * 60
				}};
				
				// Check if any value has changed
				if (currentValues.work !== streamlitValues.work || 
				    currentValues.short !== streamlitValues.short || 
				    currentValues.long !== streamlitValues.long) {{
					
					// Update the stored values
					streamlitValues.work = currentValues.work;
					streamlitValues.short = currentValues.short;
					streamlitValues.long = currentValues.long;
					
					// Update durations
					durations.work = currentValues.work;
					durations.short = currentValues.short;
					durations.long = currentValues.long;
					
					// if idle on work mode, update remaining and ring immediately
					if (mode === 'work' && !running && !celebrate) {{
						remaining = durations.work;
						updateUI();
					}}
				}}
			}}, 500);

			// initialize
			remaining = durations.work;
			updateUI();
		</script>
	</body>
</html>
"""

st.components.v1.html(html, height=720)

st.markdown("---")
st.markdown("Tips: Use the Start/Pause/Reset buttons in the timer. When a period finishes the characters meet in the middle and hearts appear; press Reset to start again.")


