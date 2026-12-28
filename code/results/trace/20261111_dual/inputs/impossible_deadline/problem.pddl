(define (problem serving) (:domain serving-po)
 (:objects r0 - room)
 (:init (idle) (window) (not-started) (at 5 (not (window))))
 (:goal (and (served) (done r0))) (:metric minimize (total-time)))
