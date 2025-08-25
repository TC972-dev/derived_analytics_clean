@@
-Future Enhancements:
-- Include third model (e.g., local vol or neural net).
-- Regime adaptive τ.
-- Dispersion-fed alerting.
+Ensemble Interaction Update:
+Skew & curvature consumed downstream now originate from blended node vols,
+so SABR’s contribution reflects its node interpolation rather than prior
+pre-computed curvature. This reduces sensitivity to individual model
+definitions of curvature and ensures leaf metrics remain reproducible
+from published node grid.