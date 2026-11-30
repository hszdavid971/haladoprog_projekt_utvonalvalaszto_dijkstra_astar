import streamlit as st
import heapq
import random
import time

#python3 -m streamlit run main.py
#FIX egyforma pálya mindkettő algoritmushoz
#jól látszódjon 

st.set_page_config(page_title="A Star Pathfinding Visualizer", layout="centered")

st.title("Projektfeladat: 24, A* algortimus")
st.subheader("Készítők: Börönte István (YA6TJF) & Hevér Szabó Dávid (LJBNP8)")

GRID_SIZE = 19

def load_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css("style.css")

if 'grid' not in st.session_state:
    st.session_state.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    st.session_state.start_pos = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
    st.session_state.end_pos = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
    
    while st.session_state.end_pos == st.session_state.start_pos:
        st.session_state.end_pos = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
        
    st.session_state.grid[st.session_state.start_pos[0]][st.session_state.start_pos[1]] = 2
    st.session_state.grid[st.session_state.end_pos[0]][st.session_state.end_pos[1]] = 3
    
    num_obstacles = 50
    placed_obstacles = 0
    while placed_obstacles < num_obstacles:
        r = random.randint(0, GRID_SIZE - 1)
        c = random.randint(0, GRID_SIZE - 1)
        if st.session_state.grid[r][c] == 0:
            st.session_state.grid[r][c] = 1
            placed_obstacles += 1

col1, col2 = st.columns(2)
with col1:
    if st.button("Pálya Generálás"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

with col2:
    run_search = st.button("A* futtatása")

def get_manhattan_distance(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

def get_valid_neighbors(pos, size, current_grid):
    neighbors = []
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for m in moves:
        nr = pos[0] + m[0]
        nc = pos[1] + m[1]
        if 0 <= nr < size and 0 <= nc < size:
            if current_grid[nr][nc] != 1:
                neighbors.append((nr, nc))
    return neighbors

grid_display = st.empty()

def draw_grid(grid_matrix, active_cell=None):
    html = '<div class="grid-container">'
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            val = grid_matrix[r][c]
            if (r, c) == active_cell:
                html += '<div class="grid-cell explored"></div>'
            elif val == 1:
                html += '<div class="grid-cell building"></div>'
            elif val == 2:
                html += '<div class="grid-cell start"></div>'
            elif val == 3:
                html += '<div class="grid-cell end"></div>'
            elif val == 5:
                html += '<div class="grid-cell explored"></div>'
            elif val == 4:
                html += '<div class="grid-cell path"></div>'
            else:
                html += '<div class="grid-cell"></div>'
    html += '</div>'
    grid_display.markdown(html, unsafe_allow_html=True)

draw_grid(st.session_state.grid)

if run_search:
    open_list = []
    heapq.heappush(open_list, (0, st.session_state.start_pos))
    came_from = {}
    g_costs = {st.session_state.start_pos: 0}
    f_costs = {st.session_state.start_pos: get_manhattan_distance(st.session_state.start_pos, st.session_state.end_pos)}
    in_open_set = {st.session_state.start_pos}
    
    found_target = False
    result_path = []
    
    while open_list:
        curr = heapq.heappop(open_list)[1]
        in_open_set.remove(curr)
        
        if curr != st.session_state.start_pos and curr != st.session_state.end_pos:
            draw_grid(st.session_state.grid, active_cell=curr)
            time.sleep(0.01)
        
        if curr == st.session_state.end_pos:
            found_target = True
            while curr in came_from:
                result_path.append(curr)
                curr = came_from[curr]
            result_path.reverse()
            break
            
        for nbr in get_valid_neighbors(curr, GRID_SIZE, st.session_state.grid):
            temp_g = g_costs[curr] + 1
            if nbr not in g_costs or temp_g < g_costs[nbr]:
                came_from[nbr] = curr
                g_costs[nbr] = temp_g
                f_costs[nbr] = temp_g + get_manhattan_distance(nbr, st.session_state.end_pos)
                if nbr not in in_open_set:
                    heapq.heappush(open_list, (f_costs[nbr], nbr))
                    in_open_set.add(nbr)
                    if nbr != st.session_state.start_pos and nbr != st.session_state.end_pos:
                        st.session_state.grid[nbr[0]][nbr[1]] = 5

    if found_target:
        for p in result_path:
            if p != st.session_state.end_pos:
                st.session_state.grid[p[0]][p[1]] = 4
                draw_grid(st.session_state.grid)
                time.sleep(0.02)