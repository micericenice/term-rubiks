#include <array>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using Cube = std::array<char, 54>;

Cube make_solved_cube() {
  Cube c{};
  const char faces[6] = {'U', 'D', 'F', 'B', 'L', 'R'};
  for (int f = 0; f < 6; ++f) {
    for (int i = 0; i < 9; ++i) {
      c[f * 9 + i] = faces[f];
    }
  }
  return c;
}

void rotate_face_cw(Cube &c, int offset) {
  std::array<char, 9> old{};
  for (int i = 0; i < 9; ++i)
    old[i] = c[offset + i];

  const int map[9]{6, 3, 0, 7, 4, 1, 8, 5, 2};
  for (int i = 0; i < 9; ++i)
    c[offset + i] = old[map[i]];
}

const int ADJ[6][12] = {
    {29, 28, 27, 47, 46, 45, 20, 19, 18, 38, 37, 36}, // U
    {24, 25, 26, 51, 52, 53, 33, 34, 35, 42, 43, 44}, // D
    {6, 7, 8, 45, 48, 51, 11, 10, 9, 44, 41, 38},     // F
    {2, 1, 0, 36, 39, 42, 15, 16, 17, 53, 50, 47},    // B
    {0, 3, 6, 18, 21, 24, 9, 12, 15, 35, 32, 29},     // L
    {8, 5, 2, 27, 30, 33, 17, 14, 11, 26, 23, 20}     // R
};

void apply_quarter_turn(Cube &c, int face_idx) {
  rotate_face_cw(c, face_idx * 9);
  char saved[3] = {c[ADJ[face_idx][9]], c[ADJ[face_idx][10]],
                   c[ADJ[face_idx][11]]};
  for (int i = 11; i >= 3; --i) {
    c[ADJ[face_idx][i]] = c[ADJ[face_idx][i - 3]];
  }
  c[ADJ[face_idx][0]] = saved[0];
  c[ADJ[face_idx][1]] = saved[1];
  c[ADJ[face_idx][2]] = saved[2];
}

int face_to_idx(char f) {
  switch (f) {
  case 'U':
    return 0;
  case 'D':
    return 1;
  case 'F':
    return 2;
  case 'B':
    return 3;
  case 'L':
    return 4;
  case 'R':
    return 5;
  default:
    return -1;
  }
}

void apply_move(Cube &c, const std::string &move) {
  if (move.empty())
    return;
  int idx = face_to_idx(move[0]);
  if (idx == -1)
    return;

  int turns = 1;
  if (move.size() > 1) {
    if (move[1] == 2)
      turns = 2;
    else if (move[1] == '\'')
      turns = 3;
  }
  for (int t = 0; t < turns; ++t) {
    apply_quarter_turn(c, idx);
  }
}

void apply_scramble(Cube &c, const std::string &scramble) {
  std::istringstream iss(scramble);
  std::string move;
  while (iss >> move) {
    apply_move(c, move);
  }
}

bool is_cross_solved(const Cube &c) {
  return c[10] == 'D' && c[25] == 'F' && c[14] == 'D' && c[52] == 'R' &&
         c[16] == 'D' && c[34] == 'B' && c[12] == 'D' && c[43] == 'L';
}

const char FACE_CHARS[6] = {'U', 'D', 'F', 'B', 'L', 'R'};
const int OPP_FACE[6] = {1, 0, 3, 2, 5, 4};
const char *MOD_STRS[3] = {"", "2", "'"};

bool dfs(Cube c, int depth, int last_face, int prev_face,
         std::vector<std::string> &path) {
  if (is_cross_solved(c))
    return true;
  if (depth == 0)
    return false;

  for (int f = 0; f < 6; ++f) {
    if (f == last_face)
      continue;
    if (last_face == OPP_FACE[f] && prev_face == f)
      continue;

    Cube next = c;
    for (int t = 1; t <= 3; ++t) {
      apply_quarter_turn(next, f);
      path.push_back(std::string(1, FACE_CHARS[f]) + MOD_STRS[t - 1]);
      if (dfs(next, depth - 1, f, last_face, path))
        return true;
      path.pop_back();
    }
  }
  return false;
}

std::string solve_cross(const Cube &start) {
  std::vector<std::string> path;
  for (int max_depth = 0; max_depth <= 8; ++max_depth) {
    if (dfs(start, max_depth, -1, 1, path)) {
      if (path.empty())
        return "Already solved!";
      std::string res;
      for (size_t i = 0; i < path.size(); ++i) {
        if (i > 0)
          res += " ";
        res += path[i];
      }
      return res;
    }
  }
  return "No cross found within 8 moves";
}

int main(int argc, char *argv[]) {
  if (argc < 2) {
    std::cerr << "Usage: solver.exe \"<scramble>\"\n";
    return 1;
  }
  Cube cube = make_solved_cube();
  apply_scramble(cube, argv[1]);
  std::cout << solve_cross(cube) << "\n";
  return 0;
}
