"""
Rock Paper Scissors - Web Server
---------------------------------
A thin Flask API layer that exposes the existing AIBrain and game logic
to the frontend. The original files (step1, step2, step3) are untouched.

Endpoints:
  POST /api/play    - Submit player move, get result + AI thinking
  POST /api/reset   - Reset the game session
  GET  /api/stats   - Get current AI stats
"""

from flask import Flask, jsonify, request, send_from_directory
import sys, os

# ── Import the original game logic (untouched) ───────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from rps_step3_terminal_game import AIBrain, get_round_result, MOVES, BEATS, COUNTER

app = Flask(__name__, static_folder="static")


# ── Session state (single-session, in-memory) ─────────────────────────────────
def fresh_state():
    return {
        "brain": AIBrain(),
        "scores": {"player": 0, "computer": 0, "tie": 0},
        "round_number": 0,
        "history": [],      # list of round dicts for the frontend log
    }

state = fresh_state()


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/play", methods=["POST"])
def play():
    global state
    data = request.get_json()
    player_move = data.get("move", "").lower()

    if player_move not in MOVES:
        return jsonify({"error": "Invalid move"}), 400

    brain = state["brain"]

    # AI picks BEFORE seeing player move (same order as terminal game)
    ai_move = brain.get_move()
    thinking = brain.get_thinking_summary()

    # Determine result
    result = get_round_result(player_move, ai_move)
    state["scores"][result] += 1
    state["round_number"] += 1

    # AI learns AFTER round
    brain.record_move(player_move)

    # Build round record for history log
    round_record = {
        "round": state["round_number"],
        "player": player_move,
        "ai": ai_move,
        "result": result,
        "thinking": thinking,
        "strategy": brain.last_strategy_used,
        "confidence": round(brain.last_confidence * 100, 1) if brain.last_confidence else 0,
        "prediction": brain.last_prediction,
    }
    state["history"].append(round_record)

    return jsonify({
        "round": round_record,
        "scores": state["scores"],
        "frequency": brain.frequency_table,
        "pattern_table": brain.pattern_table,
        "move_history": brain.move_history,
    })


@app.route("/api/reset", methods=["POST"])
def reset():
    global state
    state = fresh_state()
    return jsonify({"status": "reset"})


@app.route("/api/stats", methods=["GET"])
def stats():
    brain = state["brain"]
    return jsonify({
        "scores": state["scores"],
        "frequency": brain.frequency_table,
        "pattern_table": brain.pattern_table,
        "move_history": brain.move_history,
        "round_number": state["round_number"],
    })


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n  🧠  RPS Learning AI — Web Server")
    print("  ──────────────────────────────────")
    print("  Open: http://localhost:5000\n")
    app.run(debug=True, port=5000)
