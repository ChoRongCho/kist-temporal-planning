(define (domain hosting)
  (:requirements :strips :typing :durative-actions :negative-preconditions :equality)
  (:types type-broom)
  (:predicates
    (found_broom)
    (houseclean)
    (foodready)
  )
  (:durative-action clean
    :parameters ()
    :duration (= ?duration 5)
    :condition (and (at start (found_broom)))
    :effect (and (at end (houseclean))))
  (:durative-action cook
    :parameters ()
    :duration (= ?duration 10)
    :condition (and (over all (not (houseclean))))
    :effect (and (at end (foodready))))
)
