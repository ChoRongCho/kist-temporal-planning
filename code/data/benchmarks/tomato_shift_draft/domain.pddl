; DRAFT physical temporal/numeric model; current loaders do not support this draft.
; Public task rules: scenario.robot.json; environment truth/rules: scenarion.private.json.
; Hidden labels, sensing branches and goal arrivals require an execution adapter.
; automatic-water / automatic-cooldown are ENVIRONMENT transitions, not robot choices.
(define (domain tomato-shift-draft)
  (:requirements :strips :negative-preconditions :durative-actions :fluents :timed-initial-literals :constraints)
  (:predicates
    ; Static object categories; use conditions instead of :types.
    (tomato ?o) (stem ?o) (location ?o) (basket ?o) (box ?o) (hive ?o)
    (at ?l) (connected ?a ?b)
    (stationary) (robot-idle) (hand-empty) (carrier-empty)
    (stem-at ?s ?l)
    (on-stem ?t ?s) (tomato-at ?t ?l)
    (on-vine ?t) (stem-detected ?s)
    (observed-ripe ?t) (observed-unripe ?t)
    (observed-fresh ?t) (observed-rotten ?t)
    (scanned ?t) (holding-tomato ?t)
    (in-basket ?t ?b) (packed ?t ?x)
    (resolved ?t) (discarded ?t)
    (fallen ?t) (holding-trash ?t)
    (basket-at ?b ?l)
    (basket-loaded ?b) (holding-basket ?b)
    (packing-station ?l) (box-at ?x ?l)
    (water-ready ?s) (water-requested ?s)
    (watering ?s) (cooldown-pending ?s)
    (hive-at ?h ?l)
    (hive-closed ?h) (hive-open ?h)
    (hive-open-window ?h) (hive-close-window ?h)
    (hive-serviced ?h))
  (:functions
    (basket-count ?b) (basket-capacity ?b)
    (box-count ?x) (box-capacity ?x)
    (water-delivered ?s) (water-target ?s)
    (water-dose ?s))

  (:durative-action navigate
    :parameters (?from ?to)
    :duration (= ?duration 3)
    :condition (and (at start (location ?from)) (at start (location ?to))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (stationary)) (at start (at ?from)) (at start (connected ?from ?to)))
    :effect (and (at start (not (robot-idle))) (at start (not (stationary)))
      (at start (not (at ?from))) (at end (at ?to))
      (at end (stationary)) (at end (robot-idle))))

  (:durative-action detect
    :parameters (?s ?l)
    :duration (= ?duration 2)
    :condition (and (at start (stem ?s)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (stem-at ?s ?l)) (at start (not (stem-detected ?s)))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle)))
      (at end (robot-idle)) (at end (stem-detected ?s))))

  (:durative-action pick_tomato
    :parameters (?t ?l)
    :duration (= ?duration 2)
    :condition (and (at start (tomato ?t)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (tomato-at ?t ?l)) (at start (observed-ripe ?t))
      (over all (on-vine ?t)) (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (hand-empty)))
      (at end (robot-idle)) (at end (not (on-vine ?t)))
      (at end (holding-tomato ?t))))

  (:durative-action scan
    :parameters (?t ?l)
    :duration (= ?duration 3)
    :condition (and (at start (tomato ?t)) (at start (location ?l))
      (at start (robot-idle)) (at start (not (scanned ?t)))
      (over all (holding-tomato ?t)) (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle)))
      (at end (robot-idle)) (at end (scanned ?t))))

  (:durative-action place_in_basket
    :parameters (?t ?b)
    :duration (= ?duration 1)
    :condition (and (at start (tomato ?t)) (at start (basket ?b))
      (at start (robot-idle)) (at start (scanned ?t))
      (at start (observed-ripe ?t)) (at start (observed-fresh ?t))
      (at start (< (basket-count ?b) (basket-capacity ?b)))
      (over all (holding-tomato ?t)) (over all (basket-loaded ?b))
      (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (holding-tomato ?t))) (at end (hand-empty))
      (at end (in-basket ?t ?b)) (at end (increase (basket-count ?b) 1))))

  (:durative-action discard_tomato
    :parameters (?t)
    :duration (= ?duration 1)
    :condition (and (at start (tomato ?t))
      (at start (robot-idle)) (at start (observed-rotten ?t))
      (over all (holding-tomato ?t)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (holding-tomato ?t))) (at end (hand-empty))
      (at end (discarded ?t)) (at end (resolved ?t))))

  ; load_basket picks up a grounded basket and mounts it, leaving the hand free.
  (:durative-action load_basket
    :parameters (?b ?l)
    :duration (= ?duration 3)
    :condition (and (at start (basket ?b)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (carrier-empty)) (at start (basket-at ?b ?l))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (hand-empty)))
      (at start (not (carrier-empty))) (at start (not (basket-at ?b ?l)))
      (at end (basket-loaded ?b)) (at end (hand-empty)) (at end (robot-idle))))

  (:durative-action unload_basket
    :parameters (?b)
    :duration (= ?duration 3)
    :condition (and (at start (basket ?b))
      (at start (robot-idle)) (at start (hand-empty))
      (over all (basket-loaded ?b)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (hand-empty)))
      (at end (not (basket-loaded ?b))) (at end (carrier-empty))
      (at end (holding-basket ?b)) (at end (robot-idle))))

  (:durative-action place_basket
    :parameters (?b ?l)
    :duration (= ?duration 2)
    :condition (and (at start (basket ?b)) (at start (location ?l))
      (at start (robot-idle)) (over all (holding-basket ?b))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (holding-basket ?b))) (at end (basket-at ?b ?l))
      (at end (hand-empty))))

  ; One action transfers one fruit. A 5-fruit packing batch is NOT assumed.
  (:durative-action pack_tomato
    :parameters (?t ?b ?x ?l)
    :duration (= ?duration 2)
    :condition (and (at start (tomato ?t)) (at start (basket ?b)) (at start (box ?x)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (packing-station ?l)) (at start (observed-ripe ?t))
      (at start (observed-fresh ?t)) (at start (> (basket-count ?b) 0))
      (at start (< (box-count ?x) (box-capacity ?x)))
      (over all (in-basket ?t ?b)) (over all (basket-at ?b ?l))
      (over all (box-at ?x ?l)) (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (hand-empty)))
      (at end (robot-idle)) (at end (hand-empty))
      (at end (not (in-basket ?t ?b))) (at end (decrease (basket-count ?b) 1))
      (at end (increase (box-count ?x) 1)) (at end (packed ?t ?x))
      (at end (resolved ?t))))

  (:durative-action pick_fallen_tomato
    :parameters (?t ?l)
    :duration (= ?duration 2)
    :condition (and (at start (tomato ?t)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (tomato-at ?t ?l)) (over all (fallen ?t))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (hand-empty)))
      (at end (not (fallen ?t))) (at end (holding-trash ?t)) (at end (robot-idle))))

  (:durative-action discard_fallen_tomato
    :parameters (?t)
    :duration (= ?duration 1)
    :condition (and (at start (tomato ?t))
      (at start (robot-idle))
      (over all (holding-trash ?t)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (holding-trash ?t))) (at end (discarded ?t))
      (at end (resolved ?t)) (at end (hand-empty))))

  ; Robot presses and leaves. Water quantity is credited only at automatic shutoff.
  (:durative-action press_water_switch
    :parameters (?s ?l)
    :duration (= ?duration 1)
    :condition (and (at start (stem ?s)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (water-ready ?s)) (at start (stem-at ?s ?l))
      (at start (> (water-dose ?s) 0))
      (at start (<= (+ (water-delivered ?s) (water-dose ?s)) (water-target ?s)))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at start (not (water-ready ?s)))
      (at end (robot-idle)) (at end (water-requested ?s))))

  (:durative-action automatic-water
    :parameters (?s)
    :duration (= ?duration 60)
    :condition (and (at start (stem ?s))
      (at start (water-requested ?s)))
    :effect (and (at start (not (water-requested ?s))) (at start (watering ?s))
      (at end (not (watering ?s)))
      (at end (increase (water-delivered ?s) (water-dose ?s)))
      (at end (cooldown-pending ?s))))

  ; Conservative draft: 30 minutes AFTER water shuts off, not after button press.
  (:durative-action automatic-cooldown
    :parameters (?s)
    :duration (= ?duration 1800)
    :condition (and (at start (stem ?s))
      (at start (cooldown-pending ?s)))
    :effect (and (at start (not (cooldown-pending ?s))) (at end (water-ready ?s))))

  (:durative-action open_hive
    :parameters (?h ?l)
    :duration (= ?duration 2)
    :condition (and (at start (hive ?h)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (hive-at ?h ?l)) (at start (not (hive-serviced ?h)))
      (over all (hive-closed ?h)) (over all (hive-open-window ?h))
      (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (hive-closed ?h))) (at end (hive-open ?h))))

  (:durative-action close_hive
    :parameters (?h ?l)
    :duration (= ?duration 2)
    :condition (and (at start (hive ?h)) (at start (location ?l))
      (at start (robot-idle)) (at start (hand-empty))
      (at start (hive-at ?h ?l)) (over all (hive-open ?h))
      (over all (hive-close-window ?h)) (over all (at ?l)) (over all (stationary)))
    :effect (and (at start (not (robot-idle))) (at end (robot-idle))
      (at end (not (hive-open ?h))) (at end (hive-closed ?h))
      (at end (hive-serviced ?h))))
)
