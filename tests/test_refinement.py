import numpy as np

from fourbar_synthesis.evaluation import trajectory_error
from fourbar_synthesis.refinement import refine_candidate
from fourbar_synthesis.trajectory import generate_trajectory


def test_refinement_uses_same_geometry_as_initial_candidate():
    input_len, A, B, C = 1.0, 2.0, 2.5, 1.8
    cp = np.array([0.7, 0.3])
    initial_traj = generate_trajectory(
        np.array([0.0, 0.0]), np.array([C, 0.0]), input_len, A, B, cp
    )
    precision_pts = initial_traj[[30, 120, 240]]

    params, cost = refine_candidate(input_len, A, B, C, cp, precision_pts)

    np.testing.assert_allclose(params, [A, B, C, *cp])
    assert cost < 1e-20
    refined_traj = generate_trajectory(
        np.array([0.0, 0.0]), np.array([params[2], 0.0]),
        input_len, params[0], params[1], params[3:]
    )
    assert np.isclose(2 * cost, trajectory_error(refined_traj, precision_pts))


def test_refinement_reduces_precision_error():
    input_len, A, B, C = 1.0, 2.0, 2.5, 1.8
    target_traj = generate_trajectory(
        np.array([0.0, 0.0]), np.array([C, 0.0]),
        input_len, A, B, np.array([0.7, 0.3])
    )
    precision_pts = target_traj[[30, 120, 240]]
    initial_cp = np.array([0.75, 0.35])
    initial_traj = generate_trajectory(
        np.array([0.0, 0.0]), np.array([C, 0.0]), input_len, A, B, initial_cp
    )

    params, cost = refine_candidate(input_len, A, B, C, initial_cp, precision_pts)

    refined_traj = generate_trajectory(
        np.array([0.0, 0.0]), np.array([params[2], 0.0]),
        input_len, params[0], params[1], params[3:]
    )
    assert 2 * cost < trajectory_error(initial_traj, precision_pts)
    assert np.isclose(2 * cost, trajectory_error(refined_traj, precision_pts))
