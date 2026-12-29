# Offline Security Training Lab v0.1

A local, self-contained defensive training exercise inspired by specialist agent architecture. It does not run Decepticon, an offensive agent, a model, or an actual pentest. The workers are concurrent rule-based roles; actual checks exercise a fictional in-memory training system. No network services, real data, arbitrary shell, targets, or credentials are accepted.

## Start
On Windows, install Python 3.15 with Tkinter, then double-click Start Offline Security Lab.cmd in this repository, or run python -B app.py from the project folder. No third-party Python dependencies. The app contains five separate workers, at most three executing simultaneously. A short pacing interval allows you to watch progress; measured individual time excludes animation/pacing.

1. Select Learning baseline; click Run live checks.
2. Watch results, click a row for expected/observed values and the lesson.
3. Try Hardened fixture and compare. Baseline intentionally has missing controls and should fail 13/20 checks; hardened should pass 20/20.
4. Stop cancels remaining checks safely. Export report saves actual results; partial runs remain labeled partial and existing files will not be overwritten.

## Architecture
training_target.py: fictional data and training controls.
checks.py: five role contracts and twenty independent checks.
runner.py: bounded concurrent orchestration, fixed event stream, cancellation.
app.py: Tkinter UI and user-initiated report export.
test_lab.py: independently asserted gold expectations, queue, cancellation and scope checks.
test_ui.py: Tkinter integration tests for results, cancellation, export and compact layout.

## Run tests
Run python -B -m unittest discover -v from the project folder (a graphical Windows session is needed for Tkinter tests).

No production assurance. Real systems require separate authorized review, threat model, properly isolated environments and independently selected tests. No real system is targeted.

## Next three improvements
1. Guided lesson explanations and quiz linked to each failed check (recommended).
2. Save two reports and compare verified differences across versions.
3. Add a second fictional fixture and independent held-out checks to guard against false passes.
