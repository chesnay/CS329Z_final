#include <bits/stdc++.h>
using namespace std;
int st[] = {0, 0, 0, 1, 2};
int ed[] = {3, 4, 5, 5, 5};
int dx[] = {0, 1, 1};
int dy[] = {1, 0, 1};
char s[7][7];
int f[1 << (19)];
bool dfs()
{
    int state = 0;
    // 把表示的数组二进制压缩为int
    for (int i = 0; i < 5; i++)
        for (int j = st[i]; j < ed[i]; j++)
            state = (state << 1) | (s[i][j] == 'O');
    int &success = f[state]; // 更改ok时顺便将当前状态更新
    // f[state]:
    // == -1: lose
    // == 1 : succeed
    // == 0 : unknown
    if (success == 0)
    {
        success = -1;
        for (int i = 0; i < 5 && success < 0; i++)
        {
            for (int j = st[i]; j < ed[i] && success < 0; j++)
            {
                for (int k = 0; k < 3 && success < 0; k++)
                {
                    int jx = i, jy = j;
                    if(s[jx][jy] == '.')
                        continue;
                    while (s[jx][jy] == 'O')
                    {
                        s[jx][jy] = '.';
                        jx += dx[k];
                        jy += dy[k];
                        if (!dfs()) //敌人输了就是我方赢了
                        {
                            success = 1;
                            break;
                        }
                    }
                    //回退
                    do
                    {
                        jx -= dx[k];
                        jy -= dy[k];
                        s[jx][jy] = 'O';
                    } while (jx != i || jy != j);
                }
            }
        }
    }
    return success > 0;
}
int main()
{
    for (int i = 0; i < 5; i++)
        for (int j = st[i]; j < ed[i]; j++)
            cin >> s[i][j];
    if (dfs())
        cout << "Karlsson" << endl;
    else
        cout << "Lillebror" << endl;
}