"""
Rock Paper Scissors - Step 2: AI Brain
----------------------------------------
The AI uses two strategies simultaneously:

STRATEGY 1 — Frequency Analysis:
    Tracks how often you play Rock, Paper, Scissors overall.
    Predicts you'll play your most frequent move next.

STRATEGY 2 — Pattern Recognition (Markov Chain):
    Tracks sequences: "After you played X, what did you play next?"
    Example: If you played Rock → Scissors → Rock → Scissors,
             AI learns: "After Rock, this player usually plays Scissors"

COMBINING BOTH:
    Each strategy gets a confidence score based on how much data it has.
    The strategy with higher confidence leads the prediction.

RESULT:
    AI picks the move that BEATS the predicted player move.
"""

import random


# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────

MOVES = ["rock", "paper", "scissors"]

# What does each move BEAT?
BEATS = {
    "rock"    : "scissors",
    "scissors": "paper",
    "paper"   : "rock"
}

# What move BEATS a given move?
# This is the reverse of BEATS — used to counter a predicted move
COUNTER = {v: k for k, v in BEATS.items()}
# Result: {"scissors": "rock", "paper": "scissors", "rock": "paper"}


# ─────────────────────────────────────────────
#  AI BRAIN CLASS
# ─────────────────────────────────────────────

class AIBrain:
    """
    The AI that learns and predicts the player's moves.

    Attributes:
        move_history      : list of all moves the player has made so far
        frequency_table   : counts how often each move is played overall
        pattern_table     : counts what move follows each move
                            e.g. pattern_table["rock"]["scissors"] = 3
                            means "after rock, player played scissors 3 times"
    """

    def __init__(self):
        # Full history of player moves
        self.move_history = []

        # Strategy 1: Overall move frequency
        # { "rock": 0, "paper": 0, "scissors": 0 }
        self.frequency_table = {move: 0 for move in MOVES}

        # Strategy 2: Pattern table (Markov Chain — 1 step look-back)
        # { "rock": {"rock": 0, "paper": 0, "scissors": 0}, ... }
        self.pattern_table = {
            move: {next_move: 0 for next_move in MOVES}
            for move in MOVES
        }

        # Track what the AI thought internally (for display purposes)
        self.last_prediction    = None
        self.last_strategy_used = None
        self.last_confidence    = None


    # ─────────────────────────────────────────
    #  RECORD: Update tables after each round
    # ─────────────────────────────────────────

    def record_move(self, player_move):
        """
        Called AFTER each round to record what the player just played.
        Updates both the frequency table and the pattern table.
        """
        # Update frequency table
        self.frequency_table[player_move] += 1

        # Update pattern table — only possible after at least 1 move
        if len(self.move_history) > 0:
            previous_move = self.move_history[-1]
            self.pattern_table[previous_move][player_move] += 1

        # Add to history last (order matters!)
        self.move_history.append(player_move)


    # ─────────────────────────────────────────
    #  STRATEGY 1: Frequency Analysis
    # ─────────────────────────────────────────

    def predict_by_frequency(self):
        """
        Looks at overall move counts and predicts the player's
        most frequently played move.

        Returns:
            (predicted_move, confidence)
            confidence = how dominant the top move is (0.0 to 1.0)
        """
        total = sum(self.frequency_table.values())

        if total == 0:
            return None, 0.0

        # Find the most played move
        predicted_move = max(self.frequency_table, key=self.frequency_table.get)

        # Confidence = fraction of times this move was played
        confidence = self.frequency_table[predicted_move] / total

        return predicted_move, confidence


    # ─────────────────────────────────────────
    #  STRATEGY 2: Pattern Recognition
    # ─────────────────────────────────────────

    def predict_by_pattern(self):
        """
        Looks at what the player played AFTER their last move historically,
        and predicts they'll do the same thing again.

        Example:
            Player's last move was "rock"
            Pattern table shows: after "rock" → scissors:5, paper:2, rock:1
            Prediction: player will play "scissors" next

        Returns:
            (predicted_move, confidence)
            confidence = how dominant the top pattern is (0.0 to 1.0)
        """
        # Need at least 1 move in history to know the "previous move"
        if len(self.move_history) == 0:
            return None, 0.0

        last_move = self.move_history[-1]
        follow_up_counts = self.pattern_table[last_move]
        total = sum(follow_up_counts.values())

        # No patterns recorded yet for this move
        if total == 0:
            return None, 0.0

        # Find the most common follow-up move
        predicted_move = max(follow_up_counts, key=follow_up_counts.get)

        # Confidence = how often this pattern occurred
        confidence = follow_up_counts[predicted_move] / total

        return predicted_move, confidence


    # ─────────────────────────────────────────
    #  COMBINE: Pick best strategy and counter
    # ─────────────────────────────────────────

    def get_move(self):
        """
        The main decision function.

        1. Runs both prediction strategies
        2. Picks the one with higher confidence
        3. Returns the move that BEATS the predicted player move
        4. Falls back to random if no data is available yet

        Returns:
            computer_move (str)
        """
        freq_prediction,    freq_confidence    = self.predict_by_frequency()
        pattern_prediction, pattern_confidence = self.predict_by_pattern()

        # Case 1: No data at all — play randomly
        if freq_prediction is None and pattern_prediction is None:
            self.last_prediction    = None
            self.last_strategy_used = "random"
            self.last_confidence    = 0.0
            return random.choice(MOVES)

        # Case 2: Only frequency data available
        if pattern_prediction is None:
            best_prediction = freq_prediction
            self.last_strategy_used = "frequency"
            self.last_confidence    = freq_confidence

        # Case 3: Only pattern data available
        elif freq_prediction is None:
            best_prediction = pattern_prediction
            self.last_strategy_used = "pattern"
            self.last_confidence    = pattern_confidence

        # Case 4: Both available — pick the one with higher confidence
        else:
            if pattern_confidence >= freq_confidence:
                best_prediction = pattern_prediction
                self.last_strategy_used = "pattern"
                self.last_confidence    = pattern_confidence
            else:
                best_prediction = freq_prediction
                self.last_strategy_used = "frequency"
                self.last_confidence    = freq_confidence

        # Store prediction for display
        self.last_prediction = best_prediction

        # Return the move that BEATS the predicted player move
        return COUNTER[best_prediction]


    # ─────────────────────────────────────────
    #  DISPLAY: Show AI's internal thinking
    # ─────────────────────────────────────────

    def get_thinking_summary(self):
        """
        Returns a human-readable string explaining what the AI was thinking.
        This will be displayed in the terminal (and later in the GUI).
        """
        if self.last_strategy_used == "random":
            return "🎲 AI thinking: Not enough data yet — playing randomly."

        strategy_label = (
            "Pattern Recognition"
            if self.last_strategy_used == "pattern"
            else "Frequency Analysis"
        )

        confidence_pct = round(self.last_confidence * 100, 1)

        return (
            f"🧠 AI thinking: Used [{strategy_label}] | "
            f"Predicted you'd play [{self.last_prediction.upper()}] | "
            f"Confidence: {confidence_pct}%"
        )


    # ─────────────────────────────────────────
    #  STATS: Full breakdown for display
    # ─────────────────────────────────────────

    def get_stats(self):
        """
        Returns a formatted string showing the AI's full
        knowledge about the player so far.
        """
        total = sum(self.frequency_table.values())

        if total == 0:
            return "  No data collected yet."

        lines = ["  📈 Your Move History Analysis:"]

        # Frequency breakdown
        lines.append(f"  {'Move':<12} {'Count':<8} {'Frequency'}")
        lines.append("  " + "-" * 34)
        for move in MOVES:
            count = self.frequency_table[move]
            pct   = (count / total * 100) if total > 0 else 0
            bar   = "█" * int(pct // 5)  # simple bar chart
            lines.append(f"  {move.capitalize():<12} {count:<8} {pct:>5.1f}%  {bar}")

        # Pattern breakdown (only show if patterns exist)
        lines.append("\n  🔗 Patterns Detected (after X, you played Y):")
        for prev_move in MOVES:
            follow_ups = self.pattern_table[prev_move]
            total_follow = sum(follow_ups.values())
            if total_follow > 0:
                top = max(follow_ups, key=follow_ups.get)
                pct = follow_ups[top] / total_follow * 100
                lines.append(
                    f"  After {prev_move.capitalize():<10} → "
                    f"usually {top.capitalize():<10} ({pct:.0f}% of the time)"
                )

        return "\n".join(lines)


# ─────────────────────────────────────────────
#  QUICK TEST — Run this file directly to test
#  the AI brain in isolation (no game loop yet)
# ─────────────────────────────────────────────

if __name__ == "__main__":

    print("=" * 50)
    print("     🧠 AI BRAIN — ISOLATION TEST")
    print("=" * 50)
    print("Simulating a player who heavily favors ROCK...")
    print()

    brain = AIBrain()

    # Simulate a biased player: mostly rock, some scissors
    simulated_moves = [
        "rock", "rock", "scissors", "rock", "paper",
        "rock", "rock", "scissors", "rock", "rock",
        "paper", "rock", "scissors", "rock", "rock"
    ]

    for i, player_move in enumerate(simulated_moves):
        ai_move    = brain.get_move()
        thinking   = brain.get_thinking_summary()

        print(f"Round {i+1:>2} | Player: {player_move:<9}| AI played: {ai_move:<9}| {thinking}")

        # Record move AFTER AI has made its decision
        brain.record_move(player_move)

    print()
    print("=" * 50)
    print(brain.get_stats())
    print("=" * 50)
    print("\n✅ AI Brain working correctly. Ready to integrate into game loop.")
