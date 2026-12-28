(define (domain conc)
  (:requirements :strips :typing :durative-actions :negative-preconditions :equality)
  (:types type-part)
  (:constants a - type-part b - type-part c - type-part d - type-part e - type-part f - type-part g - type-part h - type-part i - type-part)
  (:predicates
    (got ?p - type-part)
  )
  (:durative-action nine
    :parameters ()
    :duration (= ?duration 9)
    :condition (and )
    :effect (and (at end (got a))))
  (:durative-action four1
    :parameters ()
    :duration (= ?duration 4)
    :condition (and )
    :effect (and (at end (got b))))
  (:durative-action two1
    :parameters ()
    :duration (= ?duration 2)
    :condition (and )
    :effect (and (at end (got c))))
  (:durative-action two2
    :parameters ()
    :duration (= ?duration 2)
    :condition (and (at start (got c)) (at start (got e)))
    :effect (and (at end (got f))))
  (:durative-action one1
    :parameters ()
    :duration (= ?duration 1)
    :condition (and )
    :effect (and (at end (got d))))
  (:durative-action one2
    :parameters ()
    :duration (= ?duration 1)
    :condition (and (at start (got d)))
    :effect (and (at end (got e))))
  (:durative-action one3
    :parameters ()
    :duration (= ?duration 1)
    :condition (and (at start (got c)) (at start (got e)))
    :effect (and (at end (got g))))
  (:durative-action one4
    :parameters ()
    :duration (= ?duration 1)
    :condition (and (at start (got g)))
    :effect (and (at end (got h))))
  (:durative-action one5
    :parameters ()
    :duration (= ?duration 1)
    :condition (and (at start (got b)) (at start (got h)) (at start (got f)))
    :effect (and (at end (got i)) (at end (not (got b))) (at end (not (got c))) (at end (not (got d))) (at end (not (got e))) (at end (not (got f))) (at end (not (got g))) (at end (not (got h)))))
)
