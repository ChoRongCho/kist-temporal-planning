(define (domain common-independent)
  (:requirements :strips :durative-actions)
  (:predicates (a-done) (b-done))
  (:durative-action job-a
    :parameters ()
    :duration (= ?duration 2)
    :condition (and)
    :effect (and (at end (a-done))))
  (:durative-action job-b
    :parameters ()
    :duration (= ?duration 3)
    :condition (and)
    :effect (and (at end (b-done)))))
