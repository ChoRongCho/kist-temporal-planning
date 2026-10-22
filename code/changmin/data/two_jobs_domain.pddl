(define (domain two_jobs_domain)
  (:requirements :strips :typing :durative-actions :negative-preconditions)
  (:types part)
  (:predicates (done ?p - part) (active ?p - part) (enabled ?p - part))
  (:durative-action work
    :parameters (?p - part)
    :duration (= ?duration 4)
    :condition (and
      (at start (not (done ?p)))
      (over all (enabled ?p))
      (at end (active ?p)))
    :effect (and
      (at start (active ?p))
      (at end (not (active ?p)))
      (at end (done ?p)))))
