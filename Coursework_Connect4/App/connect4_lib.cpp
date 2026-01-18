#include <vector>
#include <algorithm>
#include <cstring>

// Макрос для експорту функцій у Visual Studio
#define EXPORT __declspec(dllexport)

const int ROWS = 6;
const int COLS = 7;
const int EMPTY = 0;
const int PLAYER = 1;
const int AI = 2;

struct GameState {
    int board[ROWS][COLS];
    GameState() { reset(); }
    void reset() { std::memset(board, 0, sizeof(board)); }
};

extern "C" {
    // Додаємо EXPORT перед кожною функцією
    
    EXPORT GameState* create_game() {
        return new GameState();
    }

    EXPORT void free_game(GameState* game) {
        delete game;
    }

    EXPORT void reset_game(GameState* game) {
        game->reset();
    }

    EXPORT int check_winner(GameState* game) {
        // Горизонталь
        for (int r = 0; r < ROWS; r++)
            for (int c = 0; c < COLS - 3; c++)
                if (game->board[r][c] > 0 &&
                    game->board[r][c] == game->board[r][c+1] &&
                    game->board[r][c] == game->board[r][c+2] &&
                    game->board[r][c] == game->board[r][c+3])
                    return game->board[r][c];
        // Вертикаль
        for (int r = 0; r < ROWS - 3; r++)
            for (int c = 0; c < COLS; c++)
                if (game->board[r][c] > 0 &&
                    game->board[r][c] == game->board[r+1][c] &&
                    game->board[r][c] == game->board[r+2][c] &&
                    game->board[r][c] == game->board[r+3][c])
                    return game->board[r][c];
        // Діагональ /
        for (int r = 3; r < ROWS; r++)
            for (int c = 0; c < COLS - 3; c++)
                if (game->board[r][c] > 0 &&
                    game->board[r][c] == game->board[r-1][c+1] &&
                    game->board[r][c] == game->board[r-2][c+2] &&
                    game->board[r][c] == game->board[r-3][c+3])
                    return game->board[r][c];
        // Діагональ \ 
        for (int r = 3; r < ROWS; r++)
            for (int c = 3; c < COLS; c++)
                if (game->board[r][c] > 0 &&
                    game->board[r][c] == game->board[r-1][c-1] &&
                    game->board[r][c] == game->board[r-2][c-2] &&
                    game->board[r][c] == game->board[r-3][c-3])
                    return game->board[r][c];
        return 0;
    }

    EXPORT int make_move(GameState* game, int col, int player) {
        if (col < 0 || col >= COLS) return -1;
        for (int r = ROWS - 1; r >= 0; r--) {
            if (game->board[r][col] == EMPTY) {
                game->board[r][col] = player;
                return r;
            }
        }
        return -1;
    }

    int evaluate_board(GameState* game) {
        int winner = check_winner(game);
        if (winner == AI) return 1000;
        if (winner == PLAYER) return -1000;
        return 0; 
    }

    int minimax(GameState* game, int depth, bool isMaximizing) {
        int score = evaluate_board(game);
        if (score == 1000 || score == -1000) return score;
        if (depth == 0) return 0;

        if (isMaximizing) {
            int bestScore = -10000;
            for (int c = 0; c < COLS; c++) {
                int row = -1;
                for (int r = ROWS - 1; r >= 0; r--) {
                    if (game->board[r][c] == EMPTY) { row = r; break; }
                }
                if (row != -1) {
                    game->board[row][c] = AI;
                    bestScore = std::max(bestScore, minimax(game, depth - 1, false));
                    game->board[row][c] = EMPTY;
                }
            }
            return bestScore;
        } else {
            int bestScore = 10000;
            for (int c = 0; c < COLS; c++) {
                int row = -1;
                for (int r = ROWS - 1; r >= 0; r--) {
                    if (game->board[r][c] == EMPTY) { row = r; break; }
                }
                if (row != -1) {
                    game->board[row][c] = PLAYER;
                    bestScore = std::min(bestScore, minimax(game, depth - 1, true));
                    game->board[row][c] = EMPTY;
                }
            }
            return bestScore;
        }
    }

    EXPORT int get_ai_move(GameState* game, int depth) {
        int bestMove = -1;
        int bestScore = -10000;
        for (int c = 0; c < COLS; c++) {
            int row = -1;
            for (int r = ROWS - 1; r >= 0; r--) {
                if (game->board[r][c] == EMPTY) { row = r; break; }
            }
            if (row != -1) {
                game->board[row][c] = AI;
                int score = minimax(game, depth - 1, false);
                game->board[row][c] = EMPTY;
                if (score > bestScore) {
                    bestScore = score;
                    bestMove = c;
                }
            }
        }
        if (bestMove == -1) {
             for (int c = 0; c < COLS; c++) {
                 if (game->board[0][c] == EMPTY) return c;
             }
        }
        return bestMove;
    }
}