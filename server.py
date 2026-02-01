from http.server import BaseHTTPRequestHandler, HTTPServer
import json, uuid, os

PORT = int(os.environ.get("PORT", 8000))

rooms = {}  # room_code -> { user_id: queue[] }

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            with open("index.html", "rb") as f:
                self.wfile.write(f.read())

        elif self.path.startswith("/poll"):
            uid = self.headers.get("User-ID")
            room = self.headers.get("Room-Code")
            queue = rooms.get(room, {}).get(uid, [])
            rooms[room][uid] = []

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(queue).encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length)) if length else {}

        if self.path == "/join":
            room = data["room"]
            uid = str(uuid.uuid4())

            rooms.setdefault(room, {})
            rooms[room][uid] = []

            # avisar a los demás que llegó alguien nuevo
            for other in rooms[room]:
                if other != uid:
                    rooms[room][other].append({"new": uid})

            self.send_response(200)
            self.end_headers()
            self.wfile.write(uid.encode())

        elif self.path == "/signal":
            uid = self.headers.get("User-ID")
            room = self.headers.get("Room-Code")
            target = data["target"]

            if room in rooms and target in rooms[room]:
                rooms[room][target].append({
                    "from": uid,
                    "data": data["data"]
                })

            self.send_response(200)
            self.end_headers()

def run():
    print(f"Servidor en http://localhost:{PORT}")
    HTTPServer(("", PORT), Handler).serve_forever()

run()
