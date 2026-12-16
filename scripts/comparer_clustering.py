#!/usr/bin/env python3
"""Compare K-means and Ward hierarchical clustering on training texts."""

import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path

import matplotlib
import numpy as np
import sklearn
from matplotlib import pyplot as plt
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.metrics.pairwise import euclidean_distances
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

from comparer_baselines import LABELS, ROOT, TOKEN_PATTERN, load_rows, prepare_text


SEED = 42
SAMPLE_SIZE = 2100
SVD_COMPONENTS = 50
K_VALUES = (5, 7, 9)
REFERENCE_K = 7
KMEANS_RESTARTS = 10
DISPLAY = {"kmeans": "K-means", "cah": "CAH de Ward"}
EMOTIONS = ("Colère", "Dégoût", "Joie", "Neutre", "Peur", "Surprise", "Tristesse")
COLORS = ("#3159ac", "#087c73", "#bd5340", "#8560b3", "#b08123", "#a13e74", "#56814a")


def describe_groups(rows, vectors, assignments):
    groups = []
    for group in np.unique(assignments):
        indices = np.flatnonzero(assignments == group)
        members = vectors[indices]
        centroid = members.mean(axis=0)
        distances = np.linalg.norm(members - centroid, axis=1)
        nearest = indices[np.argsort(distances, kind="stable")[:3]]
        labels = [rows[index]["label"] for index in indices]
        counts = {label: labels.count(label) for label in LABELS}
        groups.append({
            "group": int(group), "size": len(indices), "emotions": counts,
            "examples": [{key: rows[index][key] for key in ("id", "text", "label")} for index in nearest],
        })
    return groups


def compare(corpus):
    train = load_rows(corpus)["train"]
    count = len(train)
    if count < SAMPLE_SIZE:
        raise ValueError(f"Il faut au moins {SAMPLE_SIZE} textes d’entraînement, {count} trouvés")
    indices = np.sort(np.random.default_rng(SEED).choice(count, size=SAMPLE_SIZE, replace=False))
    sample = [train[index] for index in indices]

    tfidf = TfidfVectorizer(preprocessor=prepare_text, token_pattern=TOKEN_PATTERN)
    train_vectors = tfidf.fit_transform([row["text"] for row in train])
    svd = TruncatedSVD(n_components=SVD_COMPONENTS, random_state=SEED)
    reduced = svd.fit_transform(train_vectors)
    vectors = normalize(reduced[indices])
    distances = euclidean_distances(vectors)
    np.fill_diagonal(distances, 0)

    labels = [row["label"] for row in sample]
    comparisons = {method: {} for method in DISPLAY}
    assignments = {}
    for k in K_VALUES:
        models = {
            "kmeans": KMeans(n_clusters=k, n_init=KMEANS_RESTARTS, random_state=SEED),
            "cah": AgglomerativeClustering(n_clusters=k, linkage="ward"),
        }
        for method, model in models.items():
            groups = model.fit_predict(vectors)
            assignments[f"{method}_{k}"] = groups
            comparisons[method][str(k)] = {
                "silhouette": float(silhouette_score(distances, groups, metric="precomputed")),
                "ari": float(adjusted_rand_score(labels, groups)),
                "nmi": float(normalized_mutual_info_score(labels, groups, average_method="arithmetic")),
                "groups": describe_groups(sample, vectors, groups),
            }

    pca = PCA(n_components=2, svd_solver="full")
    points = pca.fit_transform(vectors)
    report = {
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__,
                     "numpy": np.__version__, "matplotlib": matplotlib.__version__},
        "configuration": {"split": "train", "representation_fit_rows": count,
                          "cluster_sample_rows": len(sample), "sampling": "uniform_without_replacement",
                          "seed": SEED, "tfidf_vocabulary_size": len(tfidf.vocabulary_),
                          "svd_components": SVD_COMPONENTS, "normalization_after_svd": "l2",
                          "k_values": K_VALUES, "kmeans_n_init": KMEANS_RESTARTS,
                          "cah_linkage": "ward", "distance": "euclidean", "visualization_k": REFERENCE_K},
        "class_order": LABELS, "sample_label_counts": {label: labels.count(label) for label in LABELS},
        "svd_explained_variance_ratio_sum": float(svd.explained_variance_ratio_.sum()),
        "pca_explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        "comparisons": comparisons,
    }
    return report, sample, assignments, points


def plot_groups(path, points, assignments, report):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), layout="constrained",
                             gridspec_kw={"height_ratios": [1.2, 1]})
    fig.suptitle("Groupes de textes sur un même échantillon (k = 7)", fontsize=17, fontweight="bold")
    ratio_x, ratio_y = report["pca_explained_variance_ratio"]
    for col, (method, title) in enumerate(DISPLAY.items()):
        scatter, heatmap = axes[:, col]
        partition = assignments[f"{method}_{REFERENCE_K}"]
        stats = report["comparisons"][method][str(REFERENCE_K)]
        for group, color in enumerate(COLORS):
            xy = points[partition == group]
            scatter.scatter(xy[:, 0], xy[:, 1], s=10, alpha=0.55, color=color, linewidths=0)
        scatter.set(xlim=(points[:, 0].min() - 0.03, points[:, 0].max() + 0.03),
                    ylim=(points[:, 1].min() - 0.03, points[:, 1].max() + 0.03),
                    xlabel=f"Composante 1 ({ratio_x:.1%})", ylabel=f"Composante 2 ({ratio_y:.1%})")
        scatter.set_title(f"{title}  ·  silhouette {stats['silhouette']:.3f}", loc="left", fontweight="bold")
        scatter.grid(alpha=0.18)
        groups = stats["groups"]
        shares = [[group["emotions"][label] / group["size"] for label in LABELS] for group in groups]
        heatmap.imshow(shares, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        heatmap.set_xticks(range(len(EMOTIONS)), EMOTIONS, rotation=28, ha="right")
        heatmap.set_yticks(range(len(groups)), [f"G{g['group'] + 1}  ({g['size']})" for g in groups])
        for label, color in zip(heatmap.get_yticklabels(), COLORS, strict=True):
            label.set(color=color, fontweight="bold")
        for row, values in enumerate(shares):
            for idx, fraction in enumerate(values):
                heatmap.text(idx, row, f"{fraction:.0%}", ha="center", va="center", fontsize=8,
                             color="white" if fraction > 0.55 else "#102744")
        heatmap.set_title("Émotions d’origine par groupe", loc="left", fontsize=10)
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "donnees/french_emotion/corpus.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "resultats")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        report, rows, assignments, points = compare(args.corpus)
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    (output / "clustering_train.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (output / "affectations_clustering.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["id", "label", *assignments])
        for index, row in enumerate(rows):
            writer.writerow([row["id"], row["label"], *(values[index] for values in assignments.values())])
    plot_groups(output / "clustering_k7.png", points, assignments, report)
    for method, configs in report["comparisons"].items():
        for k, metrics in configs.items():
            print(f"{method:<7} k={k}  silhouette={metrics['silhouette']:.4f}  "
                  f"ARI={metrics['ari']:.4f}  NMI={metrics['nmi']:.4f}")


if __name__ == "__main__":
    main()
