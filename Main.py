import socket
from flask import Flask, request, jsonify, render_template_string
import threading
import webbrowser
from datetime import datetime
import json

app = Flask(__name__)
messages = []  # Store received messages


# Get your PC's local IP address automatically
def get_local_ip():
    """Get the local IP address of your PC"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't need to reachable
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


LOCAL_IP = get_local_ip()
PORT = 5000
WEBHOOK_URL = f"http://{LOCAL_IP}:{PORT}/webhook"

HTML_TEMPLATE = (
    HTML_TEMPLATE
) = """
<!DOCTYPE html>
<html>
<head>
    <title>Local Webhook Receiver</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Segoe UI Emoji', Roboto, sans-serif; 
            background: #36393f; 
            color: #dcddde; 
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 15px;
            border: 1px solid #202225;
        }
        
        h1 { 
            font-size: 2.5rem; 
            margin-bottom: 10px;
            color: white;
            text-shadow: 0 2px 4px rgba(0,0,0,0.5);
        }
        
        .subtitle {
            color: #b9bbbe;
            font-size: 1.1rem;
        }
        
        .url-box {
            background: #202225;
            border: 2px solid #5865f2;
            border-radius: 10px;
            padding: 15px;
            margin: 20px auto;
            max-width: 800px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 1.2rem;
            color: #57f287;
            word-break: break-all;
            text-align: center;
        }
        
        .copy-btn {
            background: #5865f2;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            font-size: 1rem;
            margin: 10px 5px;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        
        .copy-btn:hover {
            background: #4752c4;
            transform: translateY(-2px);
        }
        
        .copy-btn.copied {
            background: #57f287;
        }
        
        /* DISCORD EMBED STYLING */
        .message-list {
            padding: 20px 0;
        }
        
        .discord-message {
            background: #2f3136;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            border: 1px solid #36393f;
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
            transition: transform 0.2s;
        }
        
        .discord-message:hover {
            transform: translateY(-2px);
            border-color: #40444b;
        }
        
        .message-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 1px solid #40444b;
        }
        
        .message-username {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 600;
            color: white;
        }
        
        .bot-tag {
            background: #5865f2;
            color: white;
            font-size: 0.75rem;
            padding: 2px 6px;
            border-radius: 4px;
            text-transform: uppercase;
        }
        
        .message-time {
            color: #72767d;
            font-size: 0.9rem;
        }
        
        /* EMBED STYLING */
        .discord-embed {
            background: #2f3136;
            border-left: 4px solid #57f287;
            border-radius: 6px;
            padding: 16px;
            margin-top: 15px;
            position: relative;
            overflow: hidden;
        }
        
        .embed-color-bar {
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background-color: #57f287;
        }
        
        .embed-title {
            font-size: 1rem;
            font-weight: 700;
            color: white;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .embed-description {
            font-size: 0.95rem;
            line-height: 1.5;
            color: #dcddde;
            margin-bottom: 16px;
        }
        
        .embed-fields {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 16px;
        }
        
        .embed-field {
            flex: 1;
            min-width: 200px;
            background: rgba(79, 84, 92, 0.3);
            border-radius: 6px;
            padding: 12px;
        }
        
        .field-name {
            font-size: 0.85rem;
            font-weight: 600;
            color: #a3a6aa;
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        
        .field-value {
            font-size: 1rem;
            font-weight: 500;
            color: white;
        }
        
        .embed-footer {
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 0.85rem;
            color: #a3a6aa;
            padding-top: 16px;
            border-top: 1px solid #40444b;
        }
        
        .footer-text {
            display: flex;
            align-items: center;
            gap: 6px;
        }
        
        .timestamp {
            color: #72767d;
            font-size: 0.8rem;
        }
        
        /* FISH CATCH SPECIFIC STYLING */
        .fish-progress {
            background: rgba(87, 242, 135, 0.1);
            border: 1px solid rgba(87, 242, 135, 0.3);
            border-radius: 8px;
            padding: 15px;
            margin: 15px 0;
        }
        
        .progress-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .progress-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #57f287;
        }
        
        .fish-count {
            background: #57f287;
            color: #2f3136;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: 700;
            font-size: 1.2rem;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .stat-box {
            background: rgba(79, 84, 92, 0.4);
            border-radius: 6px;
            padding: 12px;
            text-align: center;
        }
        
        .stat-label {
            font-size: 0.85rem;
            color: #a3a6aa;
            margin-bottom: 5px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
        }
        
        .stat-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: white;
        }
        
        /* EMPTY STATE */
        .empty-state {
            text-align: center;
            padding: 80px 20px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 15px;
            border: 2px dashed #40444b;
        }
        
        .empty-icon {
            font-size: 4rem;
            margin-bottom: 20px;
            opacity: 0.5;
        }
        
        .empty-state h2 {
            color: #b9bbbe;
            margin-bottom: 10px;
        }
        
        .empty-state p {
            color: #72767d;
            max-width: 500px;
            margin: 0 auto;
        }
        
        /* JSON VIEWER TOGGLE */
        .raw-data-toggle {
            margin-top: 15px;
            text-align: right;
        }
        
        .toggle-btn {
            background: transparent;
            border: 1px solid #40444b;
            color: #72767d;
            padding: 6px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.85rem;
            transition: all 0.2s;
        }
        
        .toggle-btn:hover {
            background: #40444b;
            color: #dcddde;
        }
        
        .raw-json {
            background: #1e2124;
            border-radius: 6px;
            padding: 15px;
            margin-top: 10px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 0.85rem;
            color: #dcddde;
            white-space: pre-wrap;
            display: none;
            border: 1px solid #40444b;
        }
        
        /* STATUS BADGES */
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(87, 242, 135, 0.2);
            color: #57f287;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-left: 10px;
        }
        
        /* REFRESH CONTROLS */
        .refresh-controls {
            display: flex;
            justify-content: center;
            gap: 10px;
            margin: 20px 0;
            flex-wrap: wrap;
        }
        
        .control-btn {
            background: #40444b;
            border: none;
            color: #dcddde;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 6px;
            transition: all 0.2s;
        }
        
        .control-btn:hover {
            background: #5865f2;
            color: white;
        }
        
        .auto-refresh-indicator {
            text-align: center;
            color: #72767d;
            font-size: 0.9rem;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎣 GPO Autofish Monitor</h1>
            <p class="subtitle">Real-time fishing progress on your local network</p>
            <div class="url-box" id="urlBox">{{ webhook_url }}</div>
            <div>
                <button class="copy-btn" onclick="copyUrl()">
                    📋 Copy Webhook URL
                </button>
                <button class="copy-btn" onclick="copyExample()">
                    📝 Copy Example Payload
                </button>
            </div>
        </header>
        
        <div class="refresh-controls">
            <button class="control-btn" onclick="refreshPage()">
                🔄 Refresh Now
            </button>
            <button class="control-btn" onclick="toggleAutoRefresh()" id="autoRefreshBtn">
                ⏸️ Pause Auto-Refresh
            </button>
            <button class="control-btn" onclick="clearMessages()">
                🗑️ Clear All
            </button>
        </div>
        
        <div class="auto-refresh-indicator" id="refreshIndicator">
            Auto-refreshing every 10 seconds
        </div>
        
        <div class="message-list">
            {% if messages %}
                {% for msg in messages %}
                <div class="discord-message" id="message-{{ loop.index }}">
                    <div class="message-header">
                        <div class="message-username">
                            {% if msg.data.username %}
                                {{ msg.data.username }}
                                <span class="bot-tag">BOT</span>
                            {% else %}
                                Unknown User
                            {% endif %}
                            <span class="status-badge">
                                <span class="status-dot" style="background: #57f287; width: 8px; height: 8px; border-radius: 50%;"></span>
                                Online
                            </span>
                        </div>
                        <div class="message-time">
                            {{ msg.time }}
                            <small>({{ msg.ip }})</small>
                        </div>
                    </div>
                    
                    {% if msg.data.embeds and msg.data.embeds[0] %}
                        {% set embed = msg.data.embeds[0] %}
                        <div class="discord-embed">
                            <div class="embed-color-bar"></div>
                            <div class="embed-title">
                                {{ embed.title }}
                            </div>
                            
                            <div class="embed-description" id="desc-{{ loop.index }}">
                                {{ embed.description | replace('**', '') }}
                            </div>
                            
                            {% if 'fish' in embed.description|lower or 'fish' in embed.title|lower %}
                            <div class="fish-progress">
                                <div class="progress-header">
                                    <div class="progress-title">🎣 Current Session</div>
                                    {% set fish_num = embed.description | regex_find('[0-9]+') %}
                                    <div class="fish-count">{{ fish_num if fish_num else '10' }} fish</div>
                                </div>
                                
                                <div class="stats-grid">
                                    {% for field in embed.fields %}
                                    <div class="stat-box">
                                        <div class="stat-label">{{ field.name.split(' ')[1:] | join(' ') }}</div>
                                        <div class="stat-value">{{ field.value.split(' ')[0] }}</div>
                                        <small>{{ field.value.split(' ')[1:] | join(' ') if field.value.split(' ')|length > 1 }}</small>
                                    </div>
                                    {% endfor %}
                                    
                                    {% set total_fish = embed.fields[0].value if embed.fields else '90' %}
                                    <div class="stat-box">
                                        <div class="stat-label">🎯 Next Milestone</div>
                                        <div class="stat-value">
                                            {% set next_milestone = ((total_fish|int // 10 + 1) * 10) %}
                                            {{ next_milestone }}
                                        </div>
                                        <small>{{ next_milestone - total_fish|int }} fish to go</small>
                                    </div>
                                </div>
                                
                                <div style="margin-top: 15px; padding: 10px; background: rgba(0,0,0,0.2); border-radius: 6px;">
                                    <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                                        <span>Progress to next milestone:</span>
                                        <span>{{ total_fish|int % 10 }}/10</span>
                                    </div>
                                    <div style="height: 8px; background: #202225; border-radius: 4px; overflow: hidden;">
                                        <div style="height: 100%; width: {{ (total_fish|int % 10) * 10 }}%; background: linear-gradient(90deg, #57f287, #3ba55d); border-radius: 4px;"></div>
                                    </div>
                                </div>
                            </div>
                            {% endif %}
                            
                            {% if embed.fields and not ('fish' in embed.description|lower) %}
                            <div class="embed-fields">
                                {% for field in embed.fields %}
                                <div class="embed-field">
                                    <div class="field-name">{{ field.name }}</div>
                                    <div class="field-value">{{ field.value }}</div>
                                </div>
                                {% endfor %}
                            </div>
                            {% endif %}
                            
                            <div class="embed-footer">
                                <div class="footer-text">
                                    {% if embed.footer %}
                                        {{ embed.footer.text }}
                                    {% endif %}
                                </div>
                                <div class="timestamp">
                                    {{ embed.timestamp | format_timestamp if embed.timestamp else msg.time }}
                                </div>
                            </div>
                        </div>
                    {% else %}
                        <div class="raw-json" id="json-{{ loop.index }}">
                            {{ msg.data_pretty }}
                        </div>
                    {% endif %}
                    
                    <div class="raw-data-toggle">
                        <button class="toggle-btn" onclick="toggleRawData('json-{{ loop.index }}')">
                            📄 View Raw JSON
                        </button>
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <div class="empty-state">
                    <div class="empty-icon">🎣</div>
                    <h2>No Fishing Data Yet</h2>
                    <p>Send a POST request to the webhook URL above to start monitoring your fishing progress.</p>
                    <p>Try using this example payload:</p>
                    <div style="background: #202225; padding: 15px; border-radius: 8px; margin: 20px auto; max-width: 600px; text-align: left;">
                        <pre style="color: #57f287; font-family: monospace; overflow-x: auto;">{{ example_payload }}</pre>
                    </div>
                </div>
            {% endif %}
        </div>
    </div>

    <script>
        let autoRefreshEnabled = true;
        let autoRefreshInterval = 10000; // 10 seconds
        let refreshTimer = null;
        
        function copyUrl() {
            const url = document.getElementById('urlBox').textContent;
            navigator.clipboard.writeText(url).then(() => {
                showNotification('✅ Webhook URL copied to clipboard!');
            });
        }
        
        function copyExample() {
            const example = `{
  "embeds": [{
    "title": "🎣 GPO Autofish Progress",
    "description": "Successfully caught **15** fish!",
    "color": 65280,
    "fields": [
      {"name": "🐟 Total Fish Caught", "value": "105", "inline": true},
      {"name": "⏱️ Session Progress", "value": "15 fish in last interval", "inline": true}
    ],
    "footer": {"text": "GPO Autofish - Open Source"},
    "timestamp": "{{ current_timestamp }}"
  }],
  "username": "GPO Autofish Bot"
}`;
            navigator.clipboard.writeText(example).then(() => {
                showNotification('✅ Example payload copied!');
            });
        }
        
        function refreshPage() {
            window.location.reload();
        }
        
        function toggleAutoRefresh() {
            autoRefreshEnabled = !autoRefreshEnabled;
            const btn = document.getElementById('autoRefreshBtn');
            const indicator = document.getElementById('refreshIndicator');
            
            if (autoRefreshEnabled) {
                btn.innerHTML = '⏸️ Pause Auto-Refresh';
                indicator.textContent = 'Auto-refreshing every 10 seconds';
                startAutoRefresh();
                showNotification('✅ Auto-refresh enabled');
            } else {
                btn.innerHTML = '▶️ Resume Auto-Refresh';
                indicator.textContent = 'Auto-refresh paused';
                stopAutoRefresh();
                showNotification('⏸️ Auto-refresh paused');
            }
        }
        
        function startAutoRefresh() {
            stopAutoRefresh();
            if (autoRefreshEnabled) {
                refreshTimer = setTimeout(() => {
                    window.location.reload();
                }, autoRefreshInterval);
            }
        }
        
        function stopAutoRefresh() {
            if (refreshTimer) {
                clearTimeout(refreshTimer);
                refreshTimer = null;
            }
        }
        
        function clearMessages() {
            if (confirm('Clear all messages? This cannot be undone.')) {
                fetch('/clear', { method: 'POST' })
                    .then(() => window.location.reload());
            }
        }
        
        function toggleRawData(elementId) {
            const element = document.getElementById(elementId);
            if (element) {
                element.style.display = element.style.display === 'block' ? 'none' : 'block';
            }
        }
        
        function showNotification(message) {
            // Remove existing notification
            const existing = document.querySelector('.notification');
            if (existing) existing.remove();
            
            // Create new notification
            const notification = document.createElement('div');
            notification.className = 'notification';
            notification.textContent = message;
            notification.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                background: #57f287;
                color: #2f3136;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: 600;
                z-index: 1000;
                box-shadow: 0 4px 12px rgba(0,0,0,0.3);
                animation: slideIn 0.3s ease;
            `;
            
            // Add animation
            const style = document.createElement('style');
            style.textContent = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
            `;
            document.head.appendChild(style);
            
            document.body.appendChild(notification);
            
            // Auto-remove after 3 seconds
            setTimeout(() => {
                notification.style.animation = 'slideOut 0.3s ease';
                notification.style.transform = 'translateX(100%)';
                notification.style.opacity = '0';
                setTimeout(() => notification.remove(), 300);
            }, 3000);
        }
        
        // Format Discord timestamps
        function formatDiscordTimestamp(timestamp) {
            try {
                const date = new Date(timestamp);
                return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            } catch (e) {
                return timestamp;
            }
        }
        
        // Parse bold text in descriptions
        function parseBoldText() {
            document.querySelectorAll('.embed-description').forEach(desc => {
                const html = desc.innerHTML.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
                desc.innerHTML = html;
            });
        }
        
        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            startAutoRefresh();
            parseBoldText();
            
            // Format all timestamps
            document.querySelectorAll('.timestamp').forEach(el => {
                if (el.textContent.includes('T')) {
                    el.textContent = formatDiscordTimestamp(el.textContent);
                }
            });
            
            // Highlight fish counts
            document.querySelectorAll('.embed-description, .field-value').forEach(el => {
                const text = el.textContent;
                const fishMatch = text.match(/(\d+)\s*fish/i);
                if (fishMatch) {
                    el.innerHTML = text.replace(
                        fishMatch[0], 
                        `<span style="color: #57f287; font-weight: 700;">${fishMatch[0]}</span>`
                    );
                }
            });
        });
    </script>
</body>
</html>
"""


@app.route("/webhook", methods=["POST"])
def webhook():
    """Receive webhook messages from other devices"""
    try:
        # Get the sender's IP address
        if request.headers.get("X-Forwarded-For"):
            ip = request.headers.get("X-Forwarded-For").split(",")[0]
        else:
            ip = request.remote_addr

        # Parse the data
        if request.is_json:
            data = request.json
        elif request.form:
            data = request.form.to_dict()
        else:
            data = {"raw_data": request.data.decode("utf-8")}

        # Format timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Store the message
        messages.append(
            {
                "time": timestamp,
                "ip": ip,
                "data": data,
                "data_pretty": json.dumps(data, indent=2, ensure_ascii=False),
            }
        )

        # Keep only last 50 messages
        if len(messages) > 50:
            messages.pop(0)

        # Console log
        print(f"📥 [{timestamp}] Received from {ip}: {json.dumps(data)[:100]}...")

        return (
            jsonify(
                {
                    "status": "success",
                    "message": "Webhook received",
                    "your_ip": ip,
                    "received_at": timestamp,
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/")
def inbox():
    """Display the web interface"""
    return render_template_string(
        HTML_TEMPLATE,
        local_ip=LOCAL_IP,
        port=PORT,
        webhook_url=WEBHOOK_URL,
        messages=messages[::-1],  # Newest first
        message_count=len(messages),
        example_json='{"test": "message", "data": "from other device"}',
    )


@app.route("/clear", methods=["POST"])
def clear_messages():
    """Clear all messages"""
    global messages
    messages = []
    return jsonify({"status": "success", "message": "Messages cleared"}), 200


def start_server():
    """Start the Flask server"""
    print("\n" + "=" * 60)
    print("🚀 LOCAL WEBHOOK RECEIVER STARTED!")
    print("=" * 60)
    print(f"\n📡 YOUR LOCAL WEBHOOK URL:")
    print(f"   🔗 {WEBHOOK_URL}")
    print(f"\n🌐 ACCESS VIA:")
    print(f"   • This PC: http://localhost:{PORT}")
    print(f"   • This PC: http://127.0.0.1:{PORT}")
    print(f"   • Other devices: http://{LOCAL_IP}:{PORT}")
    print(f"\n📱 Send POST requests to {WEBHOOK_URL}")
    print(f"📊 View messages at http://{LOCAL_IP}:{PORT}")
    print("\n" + "=" * 60)

    # Open browser automatically
    threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()

    # Start Flask
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)

import re
from datetime import datetime


# Helper function to extract numbers from text
def extract_number(text):
    match = re.search(r"\d+", str(text))
    return int(match.group()) if match else 0


# Helper function to format Discord timestamps
def format_discord_timestamp(timestamp_str):
    try:
        dt = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
        return dt.strftime("%H:%M:%S")
    except:
        return timestamp_str


# Add custom filters to Jinja2
@app.template_filter("regex_find")
def regex_find_filter(text, pattern):
    match = re.search(pattern, str(text))
    return match.group() if match else ""


@app.template_filter("format_timestamp")
def format_timestamp_filter(timestamp_str):
    return format_discord_timestamp(timestamp_str)


# Add example payload to template context
@app.context_processor
def inject_example():
    return {
        "example_payload": json.dumps(
            {
                "embeds": [
                    {
                        "title": "🎣 GPO Autofish Progress",
                        "description": "Successfully caught **10** fish!",
                        "color": 65280,
                        "fields": [
                            {
                                "name": "🐟 Total Fish Caught",
                                "value": "90",
                                "inline": True,
                            },
                            {
                                "name": "⏱️ Session Progress",
                                "value": "10 fish in last interval",
                                "inline": True,
                            },
                        ],
                        "footer": {"text": "GPO Autofish - Open Source"},
                        "timestamp": datetime.now().isoformat(),
                    }
                ],
                "username": "GPO Autofish Bot",
            },
            indent=2,
        ),
        "current_timestamp": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    start_server()
