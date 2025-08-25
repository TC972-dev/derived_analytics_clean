# (Append new ensemble divergence thresholds & node publishing flags near other ENSEMBLE settings)

# New environment driven thresholds
settings.ENSEMBLE_NODE_DELTAS = [0.10, 0.25, 0.50, 0.75, 0.90]

# Absolute normal vol divergence thresholds (in nvol points)
import os
settings.ENSEMBLE_DIVERGENCE_THRESH_ATM = float(os.getenv("ENSEMBLE_DIVERGENCE_THRESH_ATM","0.15"))
settings.ENSEMBLE_DIVERGENCE_THRESH_WING = float(os.getenv("ENSEMBLE_DIVERGENCE_THRESH_WING","0.25"))
settings.ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 = float(os.getenv("ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2","0.35"))
settings.PUBLISH_ENSEMBLE_NODES = os.getenv("PUBLISH_ENSEMBLE_NODES","true").lower() == "true"