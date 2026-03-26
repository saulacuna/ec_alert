-- DAT-9364: Recalibrar threshold de ModalOptionsClosedPageviewsRatioDetector
-- El ratio modal_view/closed_pv subio de ~52 a ~72 desde febrero 2026.
-- Con threshold=1.5, upper_bound ~69.5 (siempre superado = 141 alertas/semana).
-- Con threshold=3.0, upper_bound ~81.2 (solo alertas realmente anomalas = ~9/semana).
--
-- Rollback: UPDATE alerts.detector SET config = JSON_SET(config, '$.threshold.default', 1.5) WHERE id = 19;

UPDATE alerts.detector
SET config = JSON_SET(config, '$.threshold.default', 3.0)
WHERE id = 19
  AND detector_class = 'ModalOptionsClosedPageviewsRatioDetector';
