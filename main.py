import os
import glob
import heapq


def read_tokens(path):
    """Read the whole input file as whitespace-separated byte tokens."""
    with open(path, "rb") as input_file:
        return input_file.read().split()


def solve_file(path):
    """Solve every query in one input file and write its matching .out file."""
    tokens = read_tokens(path)
    position = 0

    # Graph size and query count.
    node_count = int(tokens[position]); position += 1
    edge_count = int(tokens[position]); position += 1
    query_count = int(tokens[position]); position += 1

    # Build the adjacency list.
    adjacency = [[] for _ in range(node_count)]
    for _ in range(edge_count):
        source = int(tokens[position])
        target = int(tokens[position + 1])
        weight = int(tokens[position + 2])
        position += 3
        adjacency[source].append((target, weight))

    # Read the queries.
    query_sources = [0] * query_count
    query_targets = [0] * query_count
    for query_index in range(query_count):
        query_sources[query_index] = int(tokens[position])
        query_targets[query_index] = int(tokens[position + 1])
        position += 2

    # Group query positions by their source node.
    queries_by_source = {}
    for query_index, source in enumerate(query_sources):
        queries_by_source.setdefault(source, []).append(query_index)

    distances = [None] * node_count
    answers = [0] * query_count
    heappush = heapq.heappush
    heappop = heapq.heappop

    # Run Dijkstra once for each distinct source.
    for source, query_indices in queries_by_source.items():
        distances[source] = 0
        heap = [(0, source)]
        visited = [source]

        while heap:
            distance, node = heappop(heap)
            if distance != distances[node]:
                continue

            for neighbor, weight in adjacency[node]:
                candidate = distance + weight
                old_distance = distances[neighbor]

                if old_distance is None:
                    distances[neighbor] = candidate
                    visited.append(neighbor)
                    heappush(heap, (candidate, neighbor))
                elif candidate < old_distance:
                    distances[neighbor] = candidate
                    heappush(heap, (candidate, neighbor))

        for query_index in query_indices:
            target = query_targets[query_index]
            result = distances[target]
            answers[query_index] = result if result is not None else -1

        # Reset only the nodes touched by this search.
        for node in visited:
            distances[node] = None

    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_name = os.path.splitext(os.path.basename(path))[0] + ".out"
    output_path = os.path.join(output_dir, output_name)

    os.makedirs(output_dir, exist_ok=True)
    with open(output_path, "w") as output_file:
        output_file.write("\n".join(map(str, answers)))
        if answers:
            output_file.write("\n")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    for input_path in sorted(glob.glob(os.path.join(input_dir, "*.in"))):
        solve_file(input_path)


if __name__ == "__main__":
    main()
