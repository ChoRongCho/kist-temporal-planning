(define (domain prob_conc)
  (:requirements :strips :typing :durative-actions :negative-preconditions :equality)
  (:types type-part)
  (:constants a - type-part e - type-part)
  (:predicates
    (got ?p - type-part)
  )
  (:durative-action eight
    :parameters ()
    :duration (= ?duration 8)
    :condition (and )
    :effect (and (at end (got a))))
  (:durative-action four
    :parameters ()
    :duration (= ?duration 4)
    :condition (and )
    :effect (and ))
  (:durative-action two
    :parameters ()
    :duration (= ?duration 2)
    :condition (and )
    :effect (and ))
  (:durative-action one
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and ))
  (:durative-action garbage0
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage1
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage2
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage3
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage4
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage5
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage6
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage7
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage8
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
  (:durative-action garbage9
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got e))))
)
