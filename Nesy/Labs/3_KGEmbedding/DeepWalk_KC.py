import time
import numpy as np
import networkx as nx
from karateclub import DeepWalk
import matplotlib.pyplot as plt
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans

# Load the Zachary's Karate Club dataset
G = nx.karate_club_graph()

print("Dataset Information:")
print(f"Number of nodes: {G.number_of_nodes()}")
print(f"Number of edges: {G.number_of_edges()}")
print(f"Graph density: {nx.density(G):.4f}")




# Get the ground truth communities (based on the original split)
ground_truth = []
for node in G.nodes():
    if G.nodes[node]['club'] == 'Mr. Hi':
        ground_truth.append(0)
    else:
        ground_truth.append(1)

# Initialize and fit DeepWalk model
print("\nTraining DeepWalk model...")
deepwalk = DeepWalk(
    walk_number=10,      # Number of random walks per node
    walk_length=80,      # Length of each random walk
    dimensions=64,       # Dimension of node embeddings
    window_size=5,       # Context window size for skip-gram
    epochs=10,           # Number of training epochs
    workers=4            # Number of parallel workers
)

# Fit the model
start = time.time()
deepwalk.fit(G)
print('Fitting time: ', time.time()-start)
# Get node embeddings
embeddings = deepwalk.get_embedding()

print(f"\nEmbedding shape: {embeddings.shape}")
print(f"Sample embedding for node 0: {embeddings[0][:5]}...")  # Show first 5 dimensions

# Reduce dimensions for visualization using t-SNE
print("\nReducing dimensions for visualization...")
tsne = TSNE(n_components=2, random_state=42, perplexity=10)
embeddings_2d = tsne.fit_transform(embeddings)

# Perform clustering on embeddings
kmeans = KMeans(n_clusters=2, random_state=42)
clusters = kmeans.fit_predict(embeddings)

# Calculate clustering accuracy (compared to ground truth)
from sklearn.metrics import adjusted_rand_score
ari_score = adjusted_rand_score(ground_truth, clusters)
print(f"\nClustering Performance:")
print(f"Adjusted Rand Index: {ari_score:.4f}")

# Visualize the results
plt.figure(figsize=(15, 5))

# Plot 1: Original graph with ground truth
plt.subplot(1, 3, 1)
pos = nx.spring_layout(G, seed=42)
node_colors = [ground_truth[node] for node in G.nodes()]
nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                      cmap=plt.cm.Set1, node_size=100)
nx.draw_networkx_edges(G, pos, alpha=0.5)
nx.draw_networkx_labels(G, pos, font_size=8)
plt.title("Original Graph\n(Ground Truth Communities)")
plt.axis('off')

# Plot 2: DeepWalk embeddings visualization
plt.subplot(1, 3, 2)
scatter = plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                     c=ground_truth, cmap=plt.cm.Set1, 
                     s=50, alpha=0.8)
plt.colorbar(scatter)
plt.title("DeepWalk Embeddings (t-SNE)\nColored by Ground Truth")

# Plot 3: Clustering results
plt.subplot(1, 3, 3)
scatter = plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                     c=clusters, cmap=plt.cm.Set2, 
                     s=50, alpha=0.8)
plt.colorbar(scatter)
plt.title("K-means Clustering on Embeddings")

plt.tight_layout()
plt.show()

# Additional analysis: Node similarity
print("\nNode Similarity Analysis:")
# Calculate cosine similarity between nodes
from sklearn.metrics.pairwise import cosine_similarity

# Example: Find most similar nodes to node 0
node_idx = 0
similarities = cosine_similarity([embeddings[node_idx]], embeddings)[0]
most_similar = np.argsort(similarities)[-6:-1][::-1]  # Top 5 (excluding self)

print(f"Nodes most similar to node {node_idx}:")
for similar_node in most_similar:
    similarity = similarities[similar_node]
    same_cluster = ground_truth[node_idx] == ground_truth[similar_node]
    print(f"  Node {similar_node}: similarity={similarity:.4f}, "
          f"same cluster={same_cluster}")

# Save embeddings for later use
np.save('deepwalk_embeddings.npy', embeddings)
print(f"\nEmbeddings saved to 'deepwalk_embeddings.npy'")