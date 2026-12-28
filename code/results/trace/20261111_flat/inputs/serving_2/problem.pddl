(define (problem serving) (:domain serving-po)
 (:objects r0 r1 - room)
 (:init (idle) (window) (not-started) (at 100 (not (window))))
 (:goal (and (served) (done r0) (done r1))) (:metric minimize (total-time)))
