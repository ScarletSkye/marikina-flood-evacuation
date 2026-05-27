import heapq

class MarikinaRoutingEngine:
    def __init__(self):
        # 12 Structural Nodes representing Marikina landmarks
        self.nodes = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']
        
        # Node Names for clean, client-facing display outputs
        self.node_names = {
            'A': 'Nangka', 'B': 'Malanday', 'C': 'Tumana', 'D': 'Concepcion',
            'E': 'OLOPSC', 'F': 'Marikina Heights', 'G': 'Sports Center',
            'H': 'City Hall', 'I': 'Provident', 'J': 'IVC', 'K': 'Kalumpang',
            'L': 'Loyola Memorial'
        }
        
        # Static Node Elevation/Vulnerability Penalties (Pn)
        self.node_penalties = {
            'A': 0, 'B': 2, 'C': 3, 'D': 3, 'E': 4, 'F': 2,
            'G': 4, 'H': 6, 'I': 7, 'J': 8, 'K': 7, 'L': 6
        }
        
        # Adjacency Lists for Three-Tiered Scenario Network Architecture
        self.scenario_a_graph = {node: [] for node in self.nodes}
        self.scenario_b_graph = {node: [] for node in self.nodes}
        self.scenario_c_graph = {node: [] for node in self.nodes}
        
        self._build_graphs()

    def _build_graphs(self):
        # SCENARIO A: STANDARD ASSIGNED WEIGHTS (w)
        # Baseline clear weather travel durations (Undirected Layout)
        edges_a = [
            ('H', 'G', 2), ('G', 'C', 10), ('C', 'B', 5), ('B', 'A', 7),
            ('H', 'K', 4), ('K', 'G', 6), ('G', 'F', 9), ('F', 'B', 8),
            ('F', 'D', 5), ('D', 'B', 8), ('D', 'E', 4), ('H', 'I', 12), 
            ('I', 'J', 7), ('J', 'K', 5), ('K', 'I', 4), ('C', 'F', 6), 
            ('F', 'L', 6)
        ]
        # Upang maging undirected, idinaragdag natin ang daan sa magkabilang direksyon (src <-> dest)
        for src, dest, w in edges_a:
            self.scenario_a_graph[src].append((dest, w))
            self.scenario_a_graph[dest].append((src, w))

        # SCENARIO B: FLOOD NETWORKS (w + Pn)
        # Core Formula: Standard Weight + Static Node Elevation Penalty
        edges_b = [
            ('H', 'G', 2 + 10),    # City Hall <-> Sports Center
            ('G', 'F', 9 + 6),     # Sports Center <-> Marikina Heights
            ('F', 'C', 6 + 5),     # Marikina Heights <-> Tumana
            ('F', 'B', 8 + 4),     # Marikina Heights <-> Malanday
            ('B', 'A', 7 + 2),     # Malanday <-> Nangka
            ('G', 'C', 10 + 7),    # Sports Center <-> Tumana
            ('C', 'B', 5 + 5),     # Tumana <-> Malanday
            ('H', 'K', 4 + 13),    ('K', 'G', 6 + 11),    ('F', 'D', 5 + 5),   
            ('D', 'B', 8 + 5),     ('D', 'E', 4 + 7)
        ]
        for src, dest, weight_b in edges_b:
            self.scenario_b_graph[src].append((dest, weight_b))
            self.scenario_b_graph[dest].append((src, weight_b))

        # SCENARIO C: DYNAMIC RISK ALERT (w + Pn + R)
        # Explicit Formula: Standard Weight (w) + Node Penalty (Pn) + Risk Weight (R)
        # Calibrated and balanced for proper bidirectional tracking
        edges_c = [
            # Format: (Source, Destination, w + Pn + R)
            ('H', 'G', 2 + 10 + 1),    # City Hall <-> Sports Center
            ('G', 'F', 9 + 6 + 3),     # Sports Center <-> Marikina Heights
            ('F', 'C', 6 + 5 + 5),     # Marikina Heights <-> Tumana
            ('F', 'B', 8 + 4 + 5),     # Marikina Heights <-> Malanday
            ('B', 'A', 7 + 2 + 7),     # Malanday <-> Nangka
            
            # Low-elevation river basin roads get a massive Risk Weight (R) penalty to force detours
            ('G', 'C', 10 + 7 + 10),   # Sports Center <-> Tumana (Flooded Corridors)
            ('C', 'B', 5 + 5 + 5),     # Tumana <-> Malanday (Flooded Corridors)
            
            # Supporting system connective links
            ('H', 'K', 4 + 13 + 2),   
            ('K', 'G', 6 + 11 + 2),   
            ('F', 'D', 5 + 5 + 3),   
            ('D', 'B', 8 + 5 + 6),   
            ('D', 'E', 4 + 7 + 0)
        ]
        for src, dest, weight_c in edges_c:
            self.scenario_c_graph[src].append((dest, weight_c))
            self.scenario_c_graph[dest].append((src, weight_c))

    def run_dijkstra(self, start_node, target_node, scenario='A'):
        """ Runs a Min-Priority Queue Dijkstra traversal across the selected scenario network. """
        if scenario == 'A':
            graph = self.scenario_a_graph
        elif scenario == 'B':
            graph = self.scenario_b_graph
        else:
            graph = self.scenario_c_graph
        
        priority_queue = [(0, start_node, [start_node])]
        visited = set()

        while priority_queue:
            (cost, current_node, path) = heapq.heappop(priority_queue)

            if current_node in visited:
                continue

            visited.add(current_node)

            if current_node == target_node:
                return cost, path

            for neighbor, weight in graph[current_node]:
                if neighbor not in visited:
                    heapq.heappush(priority_queue, (cost + weight, neighbor, path + [neighbor]))

        return float("inf"), []

    def display_route_proof(self, start, target):
        """ Evaluates and renders routing outputs across all three project states. """
        print("\n" + "=" * 80)
        print(f" EVALUATING MULTI-SCENARIO PROFILE: [{self.node_names[start]}] TO [{self.node_names[target]}]")
        print("=" * 80)

        # 1. SCENARIO A RUN
        cost_a, path_a = self.run_dijkstra(start, target, scenario='A')
        if cost_a != float("inf"):
            named_a = " ➔ ".join([self.node_names[n] for n in path_a])
            print(f"\n[SCENARIO A] STANDARD ROAD NETWORK (Formula: w):")
            print(f" • Best Route: {named_a}")
            print(f" • Sequence:   {' -> '.join(path_a)}")
            print(f" • Travel Time: {cost_a} Minutes")
        else:
            print(f"\n[SCENARIO A] No road connection detected.")

        # 2. SCENARIO B RUN
        cost_b, path_b = self.run_dijkstra(start, target, scenario='B')
        if cost_b != float("inf"):
            named_b = " ➔ ".join([self.node_names[n] for n in path_b])
            print(f"\n[SCENARIO B] BASELINE FLOOD HAZARD (Formula: w + Pn):")
            print(f" • Best Route: {named_b}")
            print(f" • Sequence:   {' -> '.join(path_b)}")
            print(f" • Total Time:  {cost_b} Minutes")
        else:
            print(f"\n[SCENARIO B] Route cut off by high water level anomalies.")

        # 3. SCENARIO C RUN
        cost_c, path_c = self.run_dijkstra(start, target, scenario='C')
        if cost_c != float("inf"):
            named_c = " ➔ ".join([self.node_names[n] for n in path_c])
            print(f"\n[SCENARIO C] ACTIVE RISK CORRIDOR ALERT (Formula: w + Pn + R):")
            print(f" • Best Route: {named_c}")
            print(f" • Sequence:   {' -> '.join(path_c)}")
            print(f" • Safe Time:   {cost_c} Minutes")
            
            # Analyze if the routing paths diverged due to dynamic risk intervention
            if path_b != path_c:
                print(f"\nDYNAMIC DETOUR DETECTED: Engine automatically altered its path away")
                print(f"   from low-elevation terrain to counter severe flash flooding.")
        else:
            print(f"\n[SCENARIO C] Critical Alert: Corridors completely compromised.")
        print("=" * 80 + "\n")


# INTERACTIVE USER INTERFACE LOOP
if __name__ == "__main__":
    engine = MarikinaRoutingEngine()
    
    while True:
        print("--- MARIKINA MULTI-SCENARIO INFRASTRUCTURE ROUTING SYSTEM ---")
        print(" Available Landmarks & Location Codes:")
        counter = 0
        for code, name in engine.node_names.items():
            print(f"  [{code}] {name:<18}", end="")
            counter += 1
            if counter % 3 == 0:
                print()
                
        print("\n----------------------------------------------------------------")
        
        start_input = input("Enter START Node Code (or type 'EXIT' to quit): ").strip().upper()
        if start_input == 'EXIT':
            print("Shutting down Engine Core. Systems offline.")
            break
            
        target_input = input("Enter TARGET Node Code: ").strip().upper()
        
        if start_input in engine.nodes and target_input in engine.nodes:
            if start_input == target_input:
                print("\nAlert: Start node and target node cannot be identical.\n")
            else:
                engine.display_route_proof(start_input, target_input)
        else:
            print("\nInput Error: Invalid landmark location node markers.\n")