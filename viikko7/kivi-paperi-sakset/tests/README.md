# Browser tests

The Robot Framework suite starts the Flask application on port 8000, runs the
browser tests in headless Google Chrome, and stops the application afterward.
Do not start another copy of the app on that port while running the suite.

From the `viikko7/kivi-paperi-sakset` project directory, install the project
and test dependencies:

```sh
uv sync --dev
```

Install Google Chrome or Chromium if it is not already available, then run:

```sh
uv run robot --outputdir results tests/kps_ui.robot
```

The command exits with a non-zero status if a test fails. Robot Framework
writes `results/log.html`, `results/report.html`, and `results/output.xml`.
Selenium Manager obtains a matching ChromeDriver when needed, so the first
test run may require network access.
