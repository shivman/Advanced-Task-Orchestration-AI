#!/usr/bin/env python3
"""
Tic-Tac-Toe Game - Iterative Development Example
Demonstrates 5 CoderAgent iterations for assignment Step 2

Iteration 1: Basic board structure and display
Iteration 2: Player input handling and turn switching  
Iteration 3: Win condition checking (rows, columns, diagonals)
Iteration 4: Draw condition and game reset functionality
Iteration 5: Enhanced UI with score tracking and command system
"""

import os
import sys

class TicTacToe:
    """Tic-Tac-Toe game with iterative development features"""

    def __init__(self):
        # Iteration 1: Basic board structure
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_over = False
        self.winner = None

        # Iteration 2: Game state tracking
        self.move_count = 0
        self.game_history = []

        # Iteration 3: Enhanced features
        self.player_scores = {'X': 0, 'O': 0}
        self.game_mode = 'two_player'  # or 'ai'

        # Iteration 4: Advanced features
        self.undo_stack = []
        self.redo_stack = []

        # Iteration 5: UI enhancements
        self.clear_screen_enabled = True
        self.color_enabled = True

    def print_board(self):
        """Iteration 1: Basic board display"""
        print("\n" + "="*30)
        print("     TIC-TAC-TOE GAME")
        print("="*30)
        print()

        for i in range(3):
            print(f"     {self.board[i][0]} | {self.board[i][1]} | {self.board[i][2]}")
            if i < 2:
                print("    ---------")
        print()

    def get_player_move(self):
        """Iteration 2: Enhanced input handling"""
        while True:
            try:
                if self.current_player == 'X':
                    move = input(f"Player {self.current_player} (1-9): ")
                else:
                    move = input(f"Player {self.current_player} (1-9): ")

                # Convert 1-9 to board coordinates
                position_map = {
                    '1': (0, 0), '2': (0, 1), '3': (0, 2),
                    '4': (1, 0), '5': (1, 1), '6': (1, 2),
                    '7': (2, 0), '8': (2, 1), '9': (2, 2)
                }

                if move not in position_map:
                    print("Invalid input! Please enter a number 1-9.")
                    continue

                row, col = position_map[move]

                if self.board[row][col] != ' ':
                    print("Position already taken! Try again.")
                    continue

                return row, col

            except KeyboardInterrupt:
                print("\nGame interrupted!")
                sys.exit(0)
            except Exception as e:
                print(f"Error: {e}")
                continue

    def make_move(self, row, col):
        """Iteration 3: Enhanced move processing"""
        if self.board[row][col] == ' ':
            # Save move for undo
            self.undo_stack.append({
                'row': row,
                'col': col,
                'player': self.current_player,
                'board_state': [row[:] for row in self.board]
            })

            # Clear redo stack when new move is made
            self.redo_stack.clear()

            # Make the move
            self.board[row][col] = self.current_player
            self.move_count += 1

            # Add to game history
            self.game_history.append({
                'move': self.move_count,
                'player': self.current_player,
                'position': (row, col)
            })

            return True
        return False

    def check_win(self):
        """Iteration 3: Win condition checking"""
        # Check rows
        for row in self.board:
            if row[0] == row[1] == row[2] != ' ':
                return row[0]

        # Check columns
        for col in range(3):
            if self.board[0][col] == self.board[1][col] == self.board[2][col] != ' ':
                return self.board[0][col]

        # Check diagonals
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != ' ':
            return self.board[0][0]
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != ' ':
            return self.board[0][2]

        return None

    def check_draw(self):
        """Iteration 4: Draw condition checking"""
        return self.move_count == 9

    def switch_player(self):
        """Iteration 2: Player switching"""
        self.current_player = 'O' if self.current_player == 'X' else 'X'

    def undo_move(self):
        """Iteration 4: Undo functionality"""
        if self.undo_stack:
            last_move = self.undo_stack.pop()
            self.board = last_move['board_state']
            self.current_player = last_move['player']
            self.move_count -= 1
            self.redo_stack.append(self.game_history.pop())
            return True
        return False

    def redo_move(self):
        """Iteration 4: Redo functionality"""
        if self.redo_stack:
            move_data = self.redo_stack.pop()
            row, col = move_data['position']
            self.board[row][col] = move_data['player']
            self.current_player = 'O' if move_data['player'] == 'X' else 'X'
            self.move_count += 1
            self.game_history.append(move_data)
            return True
        return False

    def display_scores(self):
        """Iteration 3: Score display"""
        print(f"\nScores - X: {self.player_scores['X']} | O: {self.player_scores['O']}")

    def reset_game(self):
        """Iteration 4: Game reset"""
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_over = False
        self.winner = None
        self.move_count = 0
        self.game_history = []
        self.undo_stack = []
        self.redo_stack = []

    def play_game(self):
        """Main game loop with all iterations integrated"""
        print("Welcome to Tic-Tac-Toe!")
        print("Commands: 'undo', 'redo', 'reset', 'quit'")

        while True:
            self.print_board()
            self.display_scores()

            if self.game_over:
                if self.winner:
                    print(f"\n🎉 Player {self.winner} wins!")
                    self.player_scores[self.winner] += 1
                else:
                    print("\n🤝 It's a draw!")

                play_again = input("\nPlay again? (y/n): ").lower()
                if play_again == 'y':
                    self.reset_game()
                    continue
                else:
                    print("Thanks for playing!")
                    break

            print(f"\nCurrent player: {self.current_player}")
            command = input("Enter move (1-9) or command: ").lower()

            if command == 'quit':
                print("Goodbye!")
                break
            elif command == 'undo':
                if self.undo_move():
                    print("Move undone!")
                else:
                    print("No moves to undo!")
                continue
            elif command == 'redo':
                if self.redo_move():
                    print("Move redone!")
                else:
                    print("No moves to redo!")
                continue
            elif command == 'reset':
                self.reset_game()
                print("Game reset!")
                continue

            # Process regular move
            try:
                row, col = self.get_player_move()
                if self.make_move(row, col):
                    # Check for win
                    winner = self.check_win()
                    if winner:
                        self.winner = winner
                        self.game_over = True
                    elif self.check_draw():
                        self.game_over = True
                    else:
                        self.switch_player()
                else:
                    print("Invalid move!")
            except Exception as e:
                print(f"Error: {e}")

def main():
    """Main function to run the game"""
    game = TicTacToe()
    game.play_game()

if __name__ == "__main__":
    main() 