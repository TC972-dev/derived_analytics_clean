@@
-Future:
-- Integrate real multi-strike quotes
-- Implement proper butterfly density checks (second derivative test)
-- Introduce parameter regularization across maturities (temporal smoothness)
+Impact of Ensemble Refactor:
+SSVI wing shaping still influences curvature through its node vols; ensemble
+now blends at the node (delta) level before deriving skew/curvature, avoiding
+double-counting curvature structure in later aggregation.