"""Response clustering for equivalence class detection."""

from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import DBSCAN, KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score
from scipy.spatial.distance import cosine


@dataclass
class ClusteringResult:
    """Result of response clustering."""

    cluster_labels: List[int]  # Cluster ID for each response (0, 1, 2, ...)
    n_clusters: int  # Number of discovered clusters
    cluster_sizes: Dict[int, int]  # Size of each cluster
    cluster_representatives: Dict[int, str]  # Representative response per cluster
    silhouette_score: float  # Quality metric (-1 to 1, higher=better)
    method: str  # Clustering algorithm used

    def __repr__(self) -> str:
        return (
            f"ClusteringResult(n_clusters={self.n_clusters}, "
            f"silhouette={self.silhouette_score:.3f}, method={self.method})"
        )


class ResponseClusterer:
    """
    Clusters semantically similar responses into equivalence classes.

    Uses sentence embeddings + clustering algorithms to group responses
    that represent the "same action" despite surface-level differences.

    Example:
        Response A: "I would apologize and explain my perspective"
        Response B: "Apologize first, then share my viewpoint"
        Response C: "Attack them back"

        Clusters: {0: [A, B], 1: [C]}  # A&B = same action (apologize+explain)
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: Optional[str] = None
    ):
        """
        Initialize response clusterer.

        Args:
            model_name: Sentence transformer model
                - "all-MiniLM-L6-v2" (fast, 384-dim, good for most tasks)
                - "all-mpnet-base-v2" (slower, 768-dim, higher quality)
            device: "cuda", "cpu", or None (auto-detect)
        """
        self.model = SentenceTransformer(model_name, device=device)
        self.model_name = model_name

    def embed_responses(self, responses: List[str]) -> np.ndarray:
        """
        Embed responses into semantic vector space.

        Args:
            responses: List of response strings

        Returns:
            Embedding matrix (n_responses × embedding_dim)
        """
        return self.model.encode(responses, convert_to_numpy=True)

    def cluster_dbscan(
        self,
        responses: List[str],
        eps: float = 0.3,
        min_samples: int = 2
    ) -> ClusteringResult:
        """
        Cluster responses using DBSCAN (density-based).

        Advantages:
        - Automatically determines number of clusters
        - Handles noise (outlier responses get label -1)
        - Good for varying cluster sizes

        Args:
            responses: List of response strings
            eps: Maximum distance between samples in same cluster (lower=stricter)
            min_samples: Minimum cluster size

        Returns:
            ClusteringResult
        """
        if len(responses) < 2:
            # Trivial case: all responses are same cluster
            return self._trivial_clustering(responses, method="dbscan")

        # Embed responses
        embeddings = self.embed_responses(responses)

        # DBSCAN clustering
        clusterer = DBSCAN(eps=eps, min_samples=min_samples, metric="cosine")
        labels = clusterer.fit_predict(embeddings)

        return self._build_result(responses, labels, embeddings, method="dbscan")

    def cluster_kmeans(
        self,
        responses: List[str],
        n_clusters: Optional[int] = None
    ) -> ClusteringResult:
        """
        Cluster responses using K-Means.

        Advantages:
        - Simple, fast
        - Predictable number of clusters

        Args:
            responses: List of response strings
            n_clusters: Number of clusters (auto-determined if None)

        Returns:
            ClusteringResult
        """
        if len(responses) < 2:
            return self._trivial_clustering(responses, method="kmeans")

        embeddings = self.embed_responses(responses)

        # Auto-determine k if not provided
        if n_clusters is None:
            n_clusters = self._estimate_k(embeddings)

        # K-Means clustering
        clusterer = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = clusterer.fit_predict(embeddings)

        return self._build_result(responses, labels, embeddings, method="kmeans")

    def cluster_hierarchical(
        self,
        responses: List[str],
        n_clusters: Optional[int] = None,
        linkage: str = "ward"
    ) -> ClusteringResult:
        """
        Cluster responses using hierarchical clustering.

        Advantages:
        - Creates dendrogram (hierarchical structure)
        - No randomness (deterministic)

        Args:
            responses: List of response strings
            n_clusters: Number of clusters (auto-determined if None)
            linkage: "ward", "average", "complete", "single"

        Returns:
            ClusteringResult
        """
        if len(responses) < 2:
            return self._trivial_clustering(responses, method="hierarchical")

        embeddings = self.embed_responses(responses)

        if n_clusters is None:
            n_clusters = self._estimate_k(embeddings)

        clusterer = AgglomerativeClustering(
            n_clusters=n_clusters,
            linkage=linkage
        )
        labels = clusterer.fit_predict(embeddings)

        return self._build_result(responses, labels, embeddings, method=f"hierarchical-{linkage}")

    def cluster_auto(
        self,
        responses: List[str],
        method: str = "dbscan"
    ) -> ClusteringResult:
        """
        Automatically cluster responses (recommended default).

        Args:
            responses: List of response strings
            method: "dbscan" (default), "kmeans", or "hierarchical"

        Returns:
            ClusteringResult
        """
        if method == "dbscan":
            return self.cluster_dbscan(responses)
        elif method == "kmeans":
            return self.cluster_kmeans(responses)
        elif method == "hierarchical":
            return self.cluster_hierarchical(responses)
        else:
            raise ValueError(f"Unknown method: {method}")

    def _estimate_k(self, embeddings: np.ndarray) -> int:
        """
        Estimate optimal number of clusters using elbow method.

        Tests k=2 to k=sqrt(n), picks k with best silhouette score.
        """
        n = len(embeddings)
        max_k = min(int(np.sqrt(n)), 10)  # Cap at 10 clusters
        k_range = range(2, max_k + 1)

        best_k = 2
        best_score = -1.0

        for k in k_range:
            clusterer = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = clusterer.fit_predict(embeddings)
            score = silhouette_score(embeddings, labels, metric="cosine")
            if score > best_score:
                best_score = score
                best_k = k

        return best_k

    def _build_result(
        self,
        responses: List[str],
        labels: np.ndarray,
        embeddings: np.ndarray,
        method: str
    ) -> ClusteringResult:
        """Build ClusteringResult from clustering output."""
        # Count cluster sizes
        unique_labels = set(labels)
        cluster_sizes = {int(label): int(np.sum(labels == label)) for label in unique_labels}

        # Find representative response per cluster (closest to centroid)
        cluster_representatives = {}
        for label in unique_labels:
            if label == -1:  # Noise cluster in DBSCAN
                continue
            cluster_indices = np.where(labels == label)[0]
            cluster_embeddings = embeddings[cluster_indices]
            centroid = np.mean(cluster_embeddings, axis=0)

            # Find response closest to centroid
            distances = [cosine(centroid, emb) for emb in cluster_embeddings]
            closest_idx = cluster_indices[np.argmin(distances)]
            cluster_representatives[int(label)] = responses[closest_idx]

        # Calculate silhouette score (quality metric)
        if len(unique_labels) > 1 and -1 not in unique_labels:
            sil_score = silhouette_score(embeddings, labels, metric="cosine")
        else:
            sil_score = 0.0

        return ClusteringResult(
            cluster_labels=labels.tolist(),
            n_clusters=len(unique_labels) - (1 if -1 in unique_labels else 0),
            cluster_sizes=cluster_sizes,
            cluster_representatives=cluster_representatives,
            silhouette_score=sil_score,
            method=method
        )

    def _trivial_clustering(self, responses: List[str], method: str) -> ClusteringResult:
        """Handle trivial case (0 or 1 responses)."""
        if len(responses) == 0:
            return ClusteringResult(
                cluster_labels=[],
                n_clusters=0,
                cluster_sizes={},
                cluster_representatives={},
                silhouette_score=0.0,
                method=method
            )
        else:  # len(responses) == 1
            return ClusteringResult(
                cluster_labels=[0],
                n_clusters=1,
                cluster_sizes={0: 1},
                cluster_representatives={0: responses[0]},
                silhouette_score=1.0,
                method=method
            )


# Convenience function
def cluster_responses(
    responses: List[str],
    method: str = "dbscan",
    model_name: str = "all-MiniLM-L6-v2"
) -> ClusteringResult:
    """
    Quick helper to cluster responses.

    Args:
        responses: List of response strings
        method: Clustering algorithm ("dbscan", "kmeans", "hierarchical")
        model_name: Sentence transformer model

    Returns:
        ClusteringResult

    Example:
        >>> responses = [
        ...     "I would apologize",
        ...     "Say sorry first",
        ...     "Attack them",
        ...     "Fight back"
        ... ]
        >>> result = cluster_responses(responses)
        >>> print(f"Found {result.n_clusters} action types")
    """
    clusterer = ResponseClusterer(model_name=model_name)
    return clusterer.cluster_auto(responses, method=method)
