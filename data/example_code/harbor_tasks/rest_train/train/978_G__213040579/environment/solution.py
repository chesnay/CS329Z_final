#include <iostream>
#include <vector>
#include <algorithm>
#include <set>
#include <iterator>
#include <utility>
#include <queue>
#include <array>

using namespace std;

struct compare {
    bool operator()(array<int, 4> a, array<int, 4> b) const {
        return (a[1] - a[0] - a[2]) > (b[1] - b[0] - b[2]);
    }
};

int main() {
    // freopen("1.in", "r", stdin);
    int n, m; cin >> n >> m;
    set<int> exams;
    priority_queue<array<int, 4>> questions;
    for (int i=0; i<m; i++) {
        array<int, 4> inputs; cin >> inputs[0] >> inputs[1] >> inputs[2]; inputs[3] = i+1;
        exams.insert(inputs[1]);
        questions.push(inputs);
    }

    vector<int> res(n);
    for (int i=0; i<n; i++) {if (exams.find(i+1) != exams.end()) {res[i] = m+1;}}
    priority_queue<array<int, 4>, vector<array<int, 4>>, compare> study;
    for (int d=1; d<n+1; d++) {
        if (exams.find(d) != exams.end()) {
            cout << -1;
            exit(0);
        }
        if (res[d-1] == m+1) {continue;}
        while (!questions.empty() && questions.top()[0] == d) {
            study.push(questions.top());
            questions.pop();
        }
        if (study.empty()) {res[d-1] = 0;}
        else {
            array<int, 4> prepare = study.top();
            res[d-1] = prepare[3];
            study.pop();
            prepare[2] --;
            if (prepare[2] > 0) {study.push(prepare);}
            else {exams.erase(prepare[1]);}
        }
    }
    copy(res.begin(), res.end(), ostream_iterator<int>(cout, " "));
}