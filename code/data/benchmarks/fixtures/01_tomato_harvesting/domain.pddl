; Physical temporal actions; observations and routing effects are in config.json.
; Hidden tomato labels are read only by the execution environment.
(define (domain tomato-harvesting)
  (:requirements :strips :typing :durative-actions :negative-preconditions)
  (:types tomato stem location)
  (:predicates
    (at ?l - location)
    (connected ?from - location ?to - location)
    (stem-at ?s - stem ?l - location)
    (on-stem ?t - tomato ?s - stem)
    (tomato-at ?t - tomato ?l - location)
    (stationary)
    (robot-idle)
    (hand-empty)
    (on-vine ?t - tomato)
    (stem-detected ?s - stem)
    (detected ?t - tomato)
    (scanned ?t - tomato)
    (observed-ripe ?t - tomato)
    (observed-unripe ?t - tomato)
    (observed-fresh ?t - tomato)
    (observed-rotten ?t - tomato)
    (holding ?t - tomato)
    (resolved ?t - tomato)
    (loaded ?t - tomato)
    (discarded ?t - tomato))

  (:durative-action navigate
    :parameters (?from - location ?to - location)
    :duration (= ?duration 3)
    :condition (and
      (at start (robot-idle))
      (at start (hand-empty))
      (at start (at ?from))
      (at start (connected ?from ?to))
      (at start (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at start (not (at ?from)))
      (at start (not (stationary)))
      (at end (at ?to))
      (at end (stationary))))

  (:durative-action detect
    :parameters (?s - stem ?l - location)
    :duration (= ?duration 2)
    :condition (and
      (at start (robot-idle))
      (at start (hand-empty))
      (at start (stem-at ?s ?l))
      (at start (not (stem-detected ?s)))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at end (stem-detected ?s))))

  (:durative-action pick
    :parameters (?t - tomato ?l - location)
    :duration (= ?duration 2)
    :condition (and
      (at start (robot-idle))
      (at start (tomato-at ?t ?l))
      (at start (detected ?t))
      (at start (observed-ripe ?t))
      (at start (hand-empty))
      (over all (on-vine ?t))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at start (not (hand-empty)))
      (at end (not (on-vine ?t)))
      (at end (holding ?t))))

  (:durative-action scan
    :parameters (?t - tomato ?l - location)
    :duration (= ?duration 3)
    :condition (and
      (at start (robot-idle))
      (at start (not (scanned ?t)))
      (over all (holding ?t))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at end (scanned ?t))))

  (:durative-action place
    :parameters (?t - tomato)
    :duration (= ?duration 1)
    :condition (and
      (at start (robot-idle))
      (at start (observed-fresh ?t))
      (at start (scanned ?t))
      (over all (holding ?t))
      (over all (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at end (not (holding ?t)))
      (at end (loaded ?t))
      (at end (resolved ?t))
      (at end (hand-empty))))

  (:durative-action discard
    :parameters (?t - tomato)
    :duration (= ?duration 1)
    :condition (and
      (at start (robot-idle))
      (at start (observed-rotten ?t))
      (at start (scanned ?t))
      (over all (holding ?t))
      (over all (stationary)))
    :effect (and
      (at start (not (robot-idle)))
      (at end (robot-idle))
      (at end (not (holding ?t)))
      (at end (discarded ?t))
      (at end (resolved ?t))
      (at end (hand-empty))))

)
