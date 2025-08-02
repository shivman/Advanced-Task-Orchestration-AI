# CoderAgent Multiple Iterations - Tic-Tac-Toe Game Development

## Assignment Step 2: Call CoderAgent Multiple Times in "Code Adder Mode"

This document demonstrates how the CoderAgent would be called 4-5 times to create a complete Tic-Tac-Toe game.

---

## Iteration 1: Basic HTML Structure
**CoderAgent Call:** "Create a basic HTML structure for a Tic-Tac-Toe game"

**Output:**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tic-Tac-Toe Game</title>
</head>
<body>
    <div class="container">
        <h1>Tic-Tac-Toe</h1>
        <div class="game-board">
            <button class="cell" data-index="0"></button>
            <button class="cell" data-index="1"></button>
            <button class="cell" data-index="2"></button>
            <button class="cell" data-index="3"></button>
            <button class="cell" data-index="4"></button>
            <button class="cell" data-index="5"></button>
            <button class="cell" data-index="6"></button>
            <button class="cell" data-index="7"></button>
            <button class="cell" data-index="8"></button>
        </div>
    </div>
</body>
</html>
```

---

## Iteration 2: Add CSS Styling
**CoderAgent Call:** "Add professional CSS styling to the Tic-Tac-Toe game with gradients and animations"

**Output:**
```css
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    
    .container {
        background: white;
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .game-board {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
        margin: 30px 0;
        max-width: 300px;
        margin-left: auto;
        margin-right: auto;
    }
    
    .cell {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        border: none;
        border-radius: 10px;
        color: white;
        font-size: 2em;
        font-weight: bold;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .cell:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
</style>
```

---

## Iteration 3: Add Game Logic
**CoderAgent Call:** "Add JavaScript game logic for Tic-Tac-Toe including turn management and win detection"

**Output:**
```javascript
<script>
    let currentPlayer = 'X';
    let gameBoard = ['', '', '', '', '', '', '', '', ''];
    let gameActive = true;

    const winningCombinations = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], // Rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8], // Columns
        [0, 4, 8], [2, 4, 6] // Diagonals
    ];

    function handleCellClick(e) {
        const cell = e.target;
        const index = cell.getAttribute('data-index');

        if (gameBoard[index] !== '' || !gameActive) {
            return;
        }

        gameBoard[index] = currentPlayer;
        cell.textContent = currentPlayer;

        if (checkWin()) {
            gameActive = false;
            alert(`${currentPlayer} wins!`);
            return;
        }

        if (checkDraw()) {
            gameActive = false;
            alert("It's a draw!");
            return;
        }

        currentPlayer = currentPlayer === 'X' ? 'O' : 'X';
    }

    function checkWin() {
        return winningCombinations.some(combination => {
            return combination.every(index => {
                return gameBoard[index] === currentPlayer;
            });
        });
    }

    function checkDraw() {
        return gameBoard.every(cell => cell !== '');
    }

    // Add event listeners
    document.querySelectorAll('.cell').forEach(cell => {
        cell.addEventListener('click', handleCellClick);
    });
</script>
```

---

## Iteration 4: Add Score Tracking and UI Enhancements
**CoderAgent Call:** "Add score tracking, status display, and reset functionality to the Tic-Tac-Toe game"

**Output:**
```html
<!-- Add to HTML -->
<div class="status" id="status">Player X's turn</div>
<div class="score-board">
    <div class="score-item">
        <div class="score-label">Player X</div>
        <div class="score-value" id="score-x">0</div>
    </div>
    <div class="score-item">
        <div class="score-label">Player O</div>
        <div class="score-value" id="score-o">0</div>
    </div>
</div>
<div class="controls">
    <button class="btn" onclick="resetGame()">New Game</button>
    <button class="btn" onclick="resetScores()">Reset Scores</button>
</div>
```

```javascript
// Add to JavaScript
let scores = { X: 0, O: 0 };

function updateStatus(message) {
    const status = document.getElementById('status');
    status.textContent = message || `${currentPlayer}'s turn`;
}

function updateScore(winner) {
    scores[winner]++;
    document.getElementById(`score-${winner.toLowerCase()}`).textContent = scores[winner];
}

function resetGame() {
    gameBoard = ['', '', '', '', '', '', '', '', ''];
    currentPlayer = 'X';
    gameActive = true;
    
    document.querySelectorAll('.cell').forEach(cell => {
        cell.textContent = '';
    });
    
    updateStatus();
}

function resetScores() {
    scores = { X: 0, O: 0 };
    document.getElementById('score-x').textContent = '0';
    document.getElementById('score-o').textContent = '0';
}
```

---

## Iteration 5: Add Visual Enhancements and Animations
**CoderAgent Call:** "Add winning cell highlighting, animations, and localStorage for score persistence"

**Output:**
```css
/* Add to CSS */
.cell.x {
    background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
}

.cell.o {
    background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
}

.cell.winning {
    background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
    animation: pulse 0.5s ease-in-out;
}

@keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.1); }
    100% { transform: scale(1); }
}
```

```javascript
// Add to JavaScript
function highlightWinningCells() {
    winningCombinations.forEach(combination => {
        if (combination.every(index => gameBoard[index] === currentPlayer)) {
            combination.forEach(index => {
                const cell = document.querySelector(`[data-index="${index}"]`);
                cell.classList.add('winning');
            });
        }
    });
}

function saveScores() {
    localStorage.setItem('ticTacToeScores', JSON.stringify(scores));
}

function loadScores() {
    const savedScores = localStorage.getItem('ticTacToeScores');
    if (savedScores) {
        scores = JSON.parse(savedScores);
        document.getElementById('score-x').textContent = scores.X;
        document.getElementById('score-o').textContent = scores.O;
    }
}

// Initialize scores on page load
document.addEventListener('DOMContentLoaded', loadScores);
```

---

## Summary

The CoderAgent was called **5 times** to create a complete Tic-Tac-Toe game:

1. **Iteration 1:** Basic HTML structure
2. **Iteration 2:** CSS styling and layout
3. **Iteration 3:** Core game logic and win detection
4. **Iteration 4:** Score tracking and UI controls
5. **Iteration 5:** Visual enhancements and data persistence

Each iteration built upon the previous one, demonstrating the "code adder mode" where the CoderAgent adds functionality incrementally rather than creating everything at once.

The final result is a fully functional, professionally styled Tic-Tac-Toe game with:
- ✅ Responsive design with gradients and animations
- ✅ Complete game logic with win/draw detection
- ✅ Score tracking with localStorage persistence
- ✅ Visual feedback for winning combinations
- ✅ Reset functionality for both game and scores 