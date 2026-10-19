from scripts.critique_context_diagnostics import edge_changes


def test_neighborhood_change_is_local_and_counts_directed_edges():
    report = edge_changes([("a", "b"), ("b", "c")], [("a", "c"), ("b", "c")], ["a", "b", "c", "isolated"])
    assert report["retained_edges"] == 1
    assert report["replaced_edges"] == 1
    assert report["unchanged_incident_edge_neighborhoods"] == ["isolated"]


def test_identical_graph_preserves_every_neighborhood():
    report = edge_changes([("a", "b")], [("a", "b")], ["a", "b"])
    assert report["replaced_edges"] == 0
    assert report["unchanged_incident_edge_neighborhoods"] == ["a", "b"]
