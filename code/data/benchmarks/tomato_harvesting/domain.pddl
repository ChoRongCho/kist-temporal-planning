; Physical temporal actions; observations and routing effects are in config.json.
; Hidden tomato labels are read only by the execution environment.
(define (domain tomato-harvesting)
  (:requirements :strips :typing :durative-actions :negative-preconditions)
  (:types tomato stem location container)
  (:predicates
    (at ?l - location)
    (connected ?from - location ?to - location)
    (stem-at ?s - stem ?l - location)
    (on-stem ?t - tomato ?s - stem)
    (tomato-at ?t - tomato ?l - location)
    (container-at ?b - container ?l - location)
    (stationary)
    (camera-free)
    (scanner-free)
    (arm-free)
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
    (onboard-bin ?b - container)
    (resolved ?t - tomato)
    (in-bin ?t - tomato ?b - container))

  (:durative-action navigate
    :parameters (?from - location ?to - location)
    :duration (= ?duration 3)
    :condition (and
      (at start (at ?from))
      (at start (connected ?from ?to))
      (at start (stationary))
      (at start (camera-free))
      (at start (scanner-free))
      (at start (arm-free)))
    :effect (and
      (at start (not (at ?from)))
      (at start (not (stationary)))
      (at end (at ?to))
      (at end (stationary))))

  (:durative-action detect
    :parameters (?s - stem ?l - location)
    :duration (= ?duration 2)
    :condition (and
      (at start (stem-at ?s ?l))
      (at start (not (stem-detected ?s)))
      (at start (camera-free))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (camera-free)))
      (at end (camera-free))
      (at end (stem-detected ?s))))

  (:durative-action pick
    :parameters (?t - tomato ?l - location)
    :duration (= ?duration 2)
    :condition (and
      (at start (tomato-at ?t ?l))
      (at start (detected ?t))
      (at start (observed-ripe ?t))
      (at start (hand-empty))
      (at start (arm-free))
      (over all (on-vine ?t))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (hand-empty)))
      (at start (not (arm-free)))
      (at end (not (on-vine ?t)))
      (at end (holding ?t))
      (at end (arm-free))))

  (:durative-action scan
    :parameters (?t - tomato ?l - location)
    :duration (= ?duration 3)
    :condition (and
      (at start (not (scanned ?t)))
      (at start (scanner-free))
      (at start (arm-free))
      (over all (holding ?t))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (scanner-free)))
      (at start (not (arm-free)))
      (at end (scanner-free))
      (at end (arm-free))
      (at end (scanned ?t))))

  (:durative-action place
    :parameters (?t - tomato ?b - container ?l - location)
    :duration (= ?duration 1)
    :condition (and
      (at start (container-at ?b ?l))
      (at start (observed-fresh ?t))
      (at start (scanned ?t))
      (at start (arm-free))
      (over all (holding ?t))
      (over all (at ?l))
      (over all (stationary)))
    :effect (and
      (at start (not (arm-free)))
      (at end (not (holding ?t)))
      (at end (in-bin ?t ?b))
      (at end (resolved ?t))
      (at end (hand-empty))
      (at end (arm-free))))

  (:durative-action discard
    :parameters (?t - tomato ?b - container)
    :duration (= ?duration 1)
    :condition (and
      (at start (onboard-bin ?b))
      (at start (observed-rotten ?t))
      (at start (scanned ?t))
      (at start (arm-free))
      (over all (holding ?t))
      (over all (stationary)))
    :effect (and
      (at start (not (arm-free)))
      (at end (not (holding ?t)))
      (at end (in-bin ?t ?b))
      (at end (resolved ?t))
      (at end (hand-empty))
      (at end (arm-free))))

)
