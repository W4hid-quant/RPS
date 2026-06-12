"""
Rock Paper Scissors - Step 1: Core Game Logic
----------------------------------------------
- Game rules (who beats who)
- Player input handling
- Random computer move (AI comes in Step 2)
- Winner determination
- Score tracking
- Multi-round gameplay
"""

import random


# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────

MOVES = ["rock", "paper", "scissors"]

# What does each move beat?
# Key beats the Value
BEATS = {
    "rock"    : "scissors",
    "scissors": "paper",
    "paper"   : "rock"
}


# ─────────────────────────────────────────────
#  FUNCTION: Get Player Move
# ─────────────────────────────────────────────

def get_player_move():
    """
    Asks the player to enter a move.
    Keeps asking until a valid move is entered.
    Returns the move as a lowercase string.
    """
    while True:
        move = input("\nYour move (rock / paper / scissors): ").strip().lower()

        if move in MOVES:
            return move
        else:
            print("  ❌ Invalid move. Please type rock, paper, or scissors.")


# ─────────────────────────────────────────────
#  FUNCTION: Get Computer Move (Random for now)
# ─────────────────────────────────────────────

def get_computer_move():
    """
    Picks a random move for the computer.
    In Step 2, this will be replaced by AI pattern prediction.
    """
    return random.choice(MOVES)


# ─────────────────────────────────────────────
#  FUNCTION: Determine Round Winner
# ─────────────────────────────────────────────

def get_round_result(player_move, computer_move):
    """
    Compares player move and computer move.
    Returns one of: 'player', 'computer', 'tie'
    """
    if player_move == computer_move:
        return "tie"
    elif BEATS[player_move] == computer_move:
        return "player"
    else:
        return "computer"


# ─────────────────────────────────────────────
#  FUNCTION: Display Round Result
# ─────────────────────────────────────────────

def display_round_result(player_move, computer_move, result, scores):
    """
    Prints a clear summary of what happened in the round.
    """
    print(f"\n  You played    : {player_move.upper()}")
    print(f"  Computer played: {computer_move.upper()}")

    if result == "tie":
        print("  🤝 It's a TIE!")
    elif result == "player":
        print("  🎉 You WIN this round!")
    else:
        print("  💻 Computer WINS this round!")

    print(f"\n  📊 Score → You: {scores['player']}  |  Computer: {scores['computer']}  |  Ties: {scores['tie']}")


# ─────────────────────────────────────────────
#  FUNCTION: Display Final Summary
# ─────────────────────────────────────────────

def display_final_summary(scores):
    """
    Prints the final game summary after all rounds are done.
    """
    print("\n" + "=" * 45)
    print("           🏆 GAME OVER — FINAL RESULTS")
    print("=" * 45)
    print(f"  Your Wins   : {scores['player']}")
    print(f"  Computer Wins: {scores['computer']}")
    print(f"  Ties        : {scores['tie']}")
    print("-" * 45)

    if scores["player"] > scores["computer"]:
        print("  🎉 YOU WIN THE GAME! Well played!")
    elif scores["computer"] > scores["player"]:
        print("  💻 COMPUTER WINS THE GAME! Better luck next time.")
    else:
        print("  🤝 IT'S A DRAW! Evenly matched!")

    print("=" * 45)


# ─────────────────────────────────────────────
#  MAIN GAME LOOP
# ─────────────────────────────────────────────

def play_game():
    """
    Main function that runs the full game.
    Handles the round loop, scoring, and replay option.
    """
    print("=" * 45)
    print("    🪨  ROCK  PAPER  SCISSORS  ✂️")
    print("=" * 45)
    print("  Welcome! Let's play.")

    # Score tracker
    scores = {
        "player"  : 0,
        "computer": 0,
        "tie"     : 0
    }

    round_number = 0

    while True:
        round_number += 1
        print(f"\n─── Round {round_number} ───────────────────────────")

        # Get moves
        player_move   = get_player_move()
        computer_move = get_computer_move()

        # Determine result
        result = get_round_result(player_move, computer_move)

        # Update scores
        scores[result] += 1

        # Show result
        display_round_result(player_move, computer_move, result, scores)

        # Ask to continue
        print("\n  Play another round? (yes / no): ", end="")
        again = input().strip().lower()

        if again not in ["yes", "y"]:
            break

    # Show final summary
    display_final_summary(scores)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    play_game()
