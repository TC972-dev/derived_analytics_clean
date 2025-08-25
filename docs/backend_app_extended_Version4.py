@app.get("/api/diagnostics")
def diagnostics(include_scorecards: bool=False, include_calendar: bool=False, include_ensemble: bool=False):
    return diagnostics_summary(include_scorecards=include_scorecards,
                               include_calendar=include_calendar,
                               include_ensemble=include_ensemble)