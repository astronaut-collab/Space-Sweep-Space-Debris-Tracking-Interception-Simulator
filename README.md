# Space Sweep

A Python framework for tracking debris in low Earth orbit and pricing a chaser satellite's transfer to a selected object. Built from public two-line element (TLE) data and SGP4 propagation.

Bharathi Senthilkumar, with Kalaimagal. The accompanying paper is in `paper/Space_Sweep_paper.pdf`: *Space Sweep: A Simulation Framework for Debris Tracking and Virtual Interception in Low Earth Orbit*.

## The question

Can open data and open tools give a student or a small team a working picture of the debris environment in low Earth orbit, and a first-order answer to what it would cost a chaser satellite to reach a given piece of it? The answer this project gives is yes for the picture, and a textbook Hohmann estimate for the cost.

## What is here

| File | What it does |
|---|---|
| `space_sweep_pipeline.py` | The full pipeline: pull the latest catalogue from Space-Track, keep objects whose name contains DEB, propagate with SGP4 through Skyfield, keep everything below 2000 km, find pairs closer than 10 km at the current epoch, pick a target, price a Hohmann transfer from a chaser at 700 km, plot the orbits |
| `space_sweep_demo.ipynb` | A self-contained Colab notebook with no login: one real PSLV debris TLE, a synthetic chaser, a 90-minute propagation window, nearest-object search, a 3D Earth-centred plot and a worked Hohmann example |
| `paper/Space_Sweep_paper.pdf` | The writeup: motivation, TLE and SGP4 method, chaser logic, delta-v estimation, limitations |

## Running it

For the notebook, open `space_sweep_demo.ipynb` in Colab and run the cells in order. It needs `skyfield`, `numpy` and `matplotlib`, and it does not need any account.

For the full pipeline:

    pip install -r requirements.txt
    export SPACE_TRACK_USER=your_space_track_email
    export SPACE_TRACK_PASS=your_space_track_password
    python space_sweep_pipeline.py

Space-Track accounts are free (https://www.space-track.org/). The script reads the login from those two environment variables, or you can paste your own values into the `SpaceTrackClient(...)` call near the top of the file. Nothing is stored in the repository.

Two mechanical notes on `space_sweep_pipeline.py`: the credential line is a placeholder for your own login, and the `pip install` line at the top was a Colab magic, so it is left commented out. Nothing else in the script was changed.

## What it produces

From the demo notebook, at a single epoch:

- Nearest object to the synthetic chaser: PSLV DEB, 10,870 km away.
- A 3D plot of the chaser track, the debris track and the Earth, over a 90-minute window in 2-minute steps.
- A worked Hohmann transfer from 400 km to 800 km: delta-v1 = 0.109 km/s, delta-v2 = 0.108 km/s, total 0.217 km/s.

From the full pipeline, the same steps run against a 500-object Space-Track pull instead of one hardcoded TLE, with a conjunction screen at 10 km separation.

The paper reports delta-v values in the range of 0.2 to 1.0 km/s for the sample targets, which is within the capability of small chaser satellites.

## What this does not do, plainly

- **The 10,870 km figure is not an interception.** The chaser and the PSLV debris in the demo are on unrelated orbits, so the nearest-object calculation is showing that the arithmetic works, not that a rendezvous is close. A real proximity analysis needs both objects propagated to a common time of closest approach.
- **There is no collision-probability model.** Separation below a hard 10 km threshold is a screen, not a risk estimate: no covariance, no relative velocity, no probability of collision. Real conjunction assessment does all three.
- **The Hohmann numbers assume coplanar circular orbits.** Plane change, phasing, departure timing and the transfer's own duration are all ignored, and the 400 km to 800 km example is a fixed textbook case rather than a case derived from the tracked debris. Real rendezvous costs are much higher.
- **The chaser track in the pipeline plot is a circular placeholder** in the equatorial plane, not a propagated orbit. It is drawn to show the geometry.
- **TLE accuracy bounds everything.** A TLE is a mean-element fit, good to roughly a kilometre at epoch and degrading after it, so nothing here is a precision tool.

## Where this could go next

Inclination-aware transfer costing, relative motion in the Clohessy-Wiltshire frame instead of a Hohmann approximation, a covariance-based probability of collision, and a proper time-of-closest-approach search instead of a single-epoch distance screen.
