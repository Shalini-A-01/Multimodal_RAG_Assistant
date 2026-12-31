from flask import Flask, jsonify, render_template
from config import Config
from backend.routes.upload_routes import upload_bp
from backend.routes.chat_routes import chat_bp

app = Flask(__name__, template_folder="frontend/templates", static_folder="frontend/static")
app.config.from_object(Config)
app.register_blueprint(upload_bp)
app.register_blueprint(chat_bp)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/health")
def health():
    return jsonify({"success": True, "message": "Multimodal RAG Assistant API is running"})

@app.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "error": "Route not found"}), 404

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"success": False, "error": "File exceeds 25 MB limit"}), 413

if __name__ == "__main__":
    app.run(debug=True, port=5000)
