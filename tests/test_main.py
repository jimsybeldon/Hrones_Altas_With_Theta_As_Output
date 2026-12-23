from unittest.mock import patch

import numpy as np

import main


def test_main_plots_refined_trajectory():
    initial_traj = np.array([[10.0, 10.0]])
    refined_traj = np.array([[20.0, 20.0]])
    params = np.array([2.0, 2.5, 1.8, 0.7, 0.3])

    with (
        patch.object(main, "setup_logging"),
        patch.object(main, "evaluate_linkage", return_value=[
            (1.0, np.array([0.5, 0.0]), initial_traj)
        ]),
        patch.object(main, "refine_candidate", return_value=(params, 0.1)),
        patch.object(main, "generate_trajectory", return_value=refined_traj) as generate,
        patch.object(main, "plot_trajectory") as plot,
    ):
        main.main()

    args = generate.call_args.args
    np.testing.assert_array_equal(args[0], [0.0, 0.0])
    np.testing.assert_array_equal(args[1], [1.8, 0.0])
    assert args[2:5] == (main.INPUT_LEN, 2.0, 2.5)
    np.testing.assert_array_equal(args[5], [0.7, 0.3])
    assert plot.call_args.args[0] is refined_traj
