import numpy as np
from fourbar_synthesis.universe import evaluate_linkage
from fourbar_synthesis.trajectory import generate_trajectory

def test_universe_top10():
    precision_pts = np.array([
        [1.0, 0.5],
        [0.8, 1.0],
        [1.2, -0.2]
    ])

    result = evaluate_linkage(1.0, 1.5, 1.5, 1.5, precision_pts)

    assert result is not None
    assert len(result) <= 10


def test_universe_trajectory_uses_all_link_lengths():
    input_len, A, B, C = 1.0, 2.0, 2.5, 1.8
    result = evaluate_linkage(input_len, A, B, C, [[1.0, 0.5]])

    assert result
    _, cp, traj = result[0]
    expected = generate_trajectory(
        np.array([0.0, 0.0]), np.array([C, 0.0]), input_len, A, B, cp
    )
    np.testing.assert_allclose(traj, expected)

