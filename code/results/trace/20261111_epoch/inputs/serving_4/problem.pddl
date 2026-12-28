(define (problem serving) (:domain serving-po)
 (:objects r0 r1 r2 r3 - room)
 (:init (idle) (window) (not-started) (at 100 (not (window))))
 (:goal (and (served) (done r0) (done r1) (done r2) (done r3))) (:metric minimize (total-time)))
