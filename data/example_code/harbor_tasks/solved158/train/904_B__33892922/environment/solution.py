#include <iostream>

using namespace std;

int main() {
  char board[9][9];
  for (int i = 0; i < 9; i++){
    for (int j = 0; j < 9; j++){
      int r1 = i/3;
      int c1 = j/3;
      int r2 = i%3;
      int c2 = j%3;
      cin >> board[r1*3+c1][r2*3+c2];
    }
  }
  int x, y;
  cin >> x >> y;
  int r = (x-1) % 3;
  int c = (y-1) % 3;
  int count = 0;
  for (int i = 0; i < 9; i++){
    if (board[r*3+c][i] == '.'){
      board[r*3+c][i] = '!';
      count++;
    }
  }
  if (count == 0){
    for (int i = 0; i < 9; i++){
      for (int j = 0; j < 9; j++){
        if (board[i][j] == '.'){
          board[i][j] = '!';
        }
      }
    }
  }
  for (int i = 0; i < 9; i++){
    for (int j = 0; j < 9; j++){
      int r1 = i/3;
      int c1 = j/3;
      int r2 = i%3;
      int c2 = j%3;
      cout << board[r1*3+c1][r2*3+c2];
      if (j == 2 or j == 5){
        cout << " ";
      }
      else if (j == 8){
        cout << "\n";
      }
      if ((i == 2 or i == 5)and j == 8){
        cout << "\n";
      }
    }
  }
  cout << "\n";
}