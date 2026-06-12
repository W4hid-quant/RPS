"""
Rock Paper Scissors - Step 3: Full Terminal Game
-------------------------------------------------
This file combines:
  - Step 1: Core game logic (rules, scoring, input)
  - Step 2: AI Brain (frequency analysis + pattern recognition)

How it works:
  1. Player enters their move
  2. AI predicts player's move using its brain BEFORE revealing
  3. Winner is determined
  4. AI records the player's move to learn from it
  5. Repeat
"""

import random


# ═════════════════════════════════════════════
#  CONSTANTS
# ═════════════════════════════════════════════

MOVES = ["rock", "paper", "scissors"]

# What each move beats
BEATS = {
    "rock"    : "scissors",
    "scissors": "paper",
    "paper"   : "rock"
}

# What move counters/beats a given move (reverse of BEATS)
COUNTER = {v: k for k, v in BEATS.items()}


# ═════════════════════════════════════════════
#  AI BRAIN (from Step 2)
# ═════════════════════════════════════════════

class AIBrain:
    """
    Learns and predicts the player's moves using two strategies:

    Strategy 1 — Frequency Analysis:
        Tracks overall move counts and predicts the most common one.

    Strategy 2 — Pattern Recognition (Markov Chain):
        Tracks what move the player plays AFTER each move.
        e.g. "After Rock, this player usually plays Scissors"

    The strategy with higher confidence leads each prediction.
    """

    def __init__(self):
        self.move_history  = []

        # Strategy 1: overall move counts
        self.frequency_table = {move: 0 for move in MOVES}

        # Strategy 2: pattern table — pattern_table[prev][next] = count
        self.pattern_table = {
            move: {next_move: 0 for next_move in MOVES}
            for move in MOVES
        }

        # For display purposes
        self.last_prediction    = None
        self.last_strategy_used = None
        self.last_confidence    = 0.0


    def record_move(self, player_move):
        """
        Records the player's move AFTER each round.
        Updates frequency table and pattern table.
        """
        # Update pattern table before appending to history
        if len(self.move_history) > 0:
            previous_move = self.move_history[-1]
            self.pattern_table[previous_move][player_move] += 1

        # Update frequency table
        self.frequency_table[player_move] += 1

        # Append to history last
        self.move_history.append(player_move)


    def _predict_by_frequency(self):
        """
        Predicts the player's next move based on overall frequency.
        Returns (predicted_move, confidence).
        """
        total = sum(self.frequency_table.values())
        if total == 0:
            return None, 0.0

        predicted  = max(self.frequency_table, key=self.frequency_table.get)
        confidence = self.frequency_table[predicted] / total
        return predicted, confidence


    def _predict_by_pattern(self):
        """
        Predicts the player's next move based on their last move pattern.
        Returns (predicted_move, confidence).
        """
        if len(self.move_history) == 0:
            return None, 0.0

        last_move    = self.move_history[-1]
        follow_ups   = self.pattern_table[last_move]
        total        = sum(follow_ups.values())

        if total == 0:
            return None, 0.0

        predicted  = max(follow_ups, key=follow_ups.get)
        confidence = follow_ups[predicted] / total
        return predicted, confidence


    def get_move(self):
        """
        Combines both strategies.
        Picks the one with higher confidence.
        Returns the move that BEATS the predicted player move.
        """
        freq_pred,    freq_conf    = self._predict_by_frequency()
        pattern_pred, pattern_conf = self._predict_by_pattern()

        # No data yet → play randomly
        if freq_pred is None and pattern_pred is None:
            self.last_prediction    = None
            self.last_strategy_used = "random"
            self.last_confidence    = 0.0
            return random.choice(MOVES)

        # Only frequency available
        if pattern_pred is None:
            best_pred               = freq_pred
            self.last_strategy_used = "frequency"
            self.last_confidence    = freq_conf

        # Only pattern available
        elif freq_pred is None:
            best_pred               = pattern_pred
            self.last_strategy_used = "pattern"
            self.last_confidence    = pattern_conf

        # Both available → higher confidence wins
        else:
            if pattern_conf >= freq_conf:
                best_pred               = pattern_pred
                self.last_strategy_used = "pattern"
                self.last_confidence    = pattern_conf
            else:
                best_pred               = freq_pred
                self.last_strategy_used = "frequency"
                self.last_confidence    = freq_conf

        self.last_prediction = best_pred
        return COUNTER[best_pred]


    def get_thinking_summary(self):
        """Returns a string explaining the AI's last decision."""
        if self.last_strategy_used == "random":
            return "🎲 AI: Not enough data yet — played randomly."

        strategy_label = (
            "Pattern Recognition"
            if self.last_strategy_used == "pattern"
            else "Frequency Analysis"
        )
        confidence_pct = round(self.last_confidence * 100, 1)

        return (
            f"🧠 AI used [{strategy_label}] → "
            f"predicted you'd play [{self.last_prediction.upper()}] "
            f"(confidence: {confidence_pct}%)"
        )


    def get_stats(self):
        """Returns a formatted stats table of what the AI knows."""
        total = sum(self.frequency_table.values())

        if total == 0:
            return "  No data collected yet."

        lines = ["\n  📊 What AI knows about you:"]
        lines.append(f"  {'Move':<12} {'Count':<8} {'Frequency':<10} Chart")
        lines.append("  " + "─" * 42)

        for move in MOVES:
            count = self.frequency_table[move]
            pct   = (count / total * 100) if total > 0 else 0
            bar   = "█" * int(pct // 5)
            lines.append(
                f"  {move.capitalize():<12} {count:<8} {pct:>5.1f}%     {bar}"
            )

        lines.append("\n  🔗 Patterns detected:")
        pattern_found = False
        for prev in MOVES:
            follow_ups  = self.pattern_table[prev]
            total_folow = sum(follow_ups.values())
            if total_folow > 0:
                top = max(follow_ups, key=follow_ups.get)
                pct = follow_ups[top] / total_folow * 100
                lines.append(
                    f"  After {prev.capitalize():<10} → "
                    f"{top.capitalize():<12} ({pct:.0f}% of the time)"
                )
                pattern_found = True

        if not pattern_found:
            lines.append("  Not enough rounds to detect patterns yet.")

        return "\n".join(lines)


# ═════════════════════════════════════════════
#  GAME LOGIC (from Step 1)
# ═════════════════════════════════════════════

def get_player_move():
    """
    Prompts the player for their move.
    Keeps asking until a valid move is entered.
    Also accepts 'q' to quit and 's' to see stats.
    """
    while True:
        raw = input("\n  Your move (rock / paper / scissors) | [s]tats | [q]uit: ")
        move = raw.strip().lower()

        if move in MOVES:
            return move
        elif move in ["q", "quit"]:
            return "quit"
        elif move in ["s", "stats"]:
            return "stats"
        else:
            print("  ❌ Invalid input. Type rock, paper, scissors, s, or q.")


def get_round_result(player_move, computer_move):
    """
    Compares player and computer moves.
    Returns 'player', 'computer', or 'tie'.
    """
    if player_move == computer_move:
        return "tie"
    elif BEATS[player_move] == computer_move:
        return "player"
    else:
        return "computer"


def display_round_result(round_num, player_move, computer_move, result, scores):
    """Prints a clear round summary with updated scores."""
    print()
    print(f"  ┌─── Round {round_num} Result ───────────────────┐")
    print(f"  │  You played    :  {player_move.upper():<26}│")
    print(f"  │  AI played     :  {computer_move.upper():<26}│")
    print(f"  │                                          │")

    if result == "tie":
        outcome = "🤝  TIE!"
    elif result == "player":
        outcome = "🎉  YOU WIN this round!"
    else:
        outcome = "🤖  AI WINS this round!"

    print(f"  │  {outcome:<42}│")
    print(f"  │                                          │")
    print(f"  │  Score → You: {scores['player']}  |  AI: {scores['computer']}  |  Ties: {scores['tie']:<6}│")
    print(f"  └──────────────────────────────────────────┘")


def display_final_summary(scores, total_rounds, brain):
    """Prints the full end-of-game summary including AI stats."""
    print()
    print("  ╔══════════════════════════════════════════╗")
    print("  ║         🏆  GAME OVER — FINAL RESULTS   ║")
    print("  ╠══════════════════════════════════════════╣")
    print(f"  ║  Total Rounds  : {total_rounds:<24}║")
    print(f"  ║  Your Wins     : {scores['player']:<24}║")
    print(f"  ║  AI Wins       : {scores['computer']:<24}║")
    print(f"  ║  Ties          : {scores['tie']:<24}║")
    print("  ╠══════════════════════════════════════════╣")

    if scores["player"] > scores["computer"]:
        verdict = "🎉  YOU WIN THE GAME!"
    elif scores["computer"] > scores["player"]:
        verdict = "🤖  AI WINS THE GAME!"
    else:
        verdict = "🤝  IT'S A DRAW!"

    print(f"  ║  {verdict:<42}║")
    print("  ╚══════════════════════════════════════════╝")

    # Show what AI learned about the player
    print(brain.get_stats())


# ═════════════════════════════════════════════
#  MAIN GAME LOOP
# ═════════════════════════════════════════════

def play_game():
    """
    Main game loop.
    Ties together the AI Brain and game logic.

    Order per round (IMPORTANT):
      1. AI predicts and picks its move  ← must happen BEFORE player reveals
      2. Player enters their move
      3. Determine and display result
      4. AI records the player's move    ← must happen AFTER round ends
    """

    print()
    print("  ╔══════════════════════════════════════════╗")
    print("  ║   🪨  ROCK   📄  PAPER   ✂️  SCISSORS   ║")
    print("  ║         with a Learning AI 🧠            ║")
    print("  ╚══════════════════════════════════════════╝")
    print("  The AI will learn your patterns over time.")
    print("  Try to be unpredictable!")
    print()

    brain  = AIBrain()
    scores = {"player": 0, "computer": 0, "tie": 0}
    round_number = 0

    while True:

        # ── Step A: AI picks its move (BEFORE player input) ──────────
        ai_move = brain.get_move()

        # ── Step B: Get player's move ─────────────────────────────────
        player_input = get_player_move()

        # Handle special commands
        if player_input == "quit":
            print("\n  Ending game early...\n")
            break

        if player_input == "stats":
            print(brain.get_stats())
            # Re-ask for actual move (AI already decided, reuse same move)
            print("\n  Now enter your move for this round:")
            while True:
                player_input = input(
                    "  Your move (rock / paper / scissors): "
                ).strip().lower()
                if player_input in MOVES:
                    break
                print("  ❌ Invalid. Type rock, paper, or scissors.")

        player_move   = player_input
        round_number += 1

        # ── Step C: Determine result ──────────────────────────────────
        result = get_round_result(player_move, ai_move)
        scores[result] += 1

        # ── Step D: Show round result and AI thinking ─────────────────
        display_round_result(round_number, player_move, ai_move, result, scores)
        print(f"\n  {brain.get_thinking_summary()}")

        # ── Step E: AI learns from this round ─────────────────────────
        brain.record_move(player_move)

        # ── Step F: Ask to continue ───────────────────────────────────
        print()
        again = input("  Play next round? (yes / no): ").strip().lower()
        if again not in ["yes", "y"]:
            break

    # Show final results
    display_final_summary(scores, round_number, brain)


# ═════════════════════════════════════════════
#  ENTRY POINT
# ═════════════════════════════════════════════

if __name__ == "__main__":
    play_game()
