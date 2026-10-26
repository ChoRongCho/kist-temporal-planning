; Time unit: minutes. The kettle can run while the robot prepares a snack.
(define (domain temporal-tea)
  (:requirements :strips :durative-actions)

  (:predicates
    (robot-free)
    (kettle-free)
    (kettle-filled)
    (water-hot)
    (tea-bag-ready)
    (snack-ingredients-ready)
    (tea-ready)
    (snack-ready)
    (served)
  )

  ; Automatic heating occupies the kettle, but leaves the robot available.
  (:durative-action boil-water
    :parameters ()
    :duration (= ?duration 5)
    :condition (and
      (at start (kettle-free))
      (at start (kettle-filled))
    )
    :effect (and
      (at start (not (kettle-free)))
      (at start (not (kettle-filled)))
      (at end (kettle-free))
      (at end (water-hot))
    )
  )

  ; Manual work occupies the single robot for the entire action.
  (:durative-action prepare-snack
    :parameters ()
    :duration (= ?duration 4)
    :condition (and
      (at start (robot-free))
      (at start (snack-ingredients-ready))
    )
    :effect (and
      (at start (not (robot-free)))
      (at start (not (snack-ingredients-ready)))
      (at end (robot-free))
      (at end (snack-ready))
    )
  )

  ; For this small example, the robot attends the tea for all three minutes.
  (:durative-action brew-tea
    :parameters ()
    :duration (= ?duration 3)
    :condition (and
      (at start (robot-free))
      (at start (water-hot))
      (at start (tea-bag-ready))
    )
    :effect (and
      (at start (not (robot-free)))
      (at start (not (water-hot)))
      (at start (not (tea-bag-ready)))
      (at end (robot-free))
      (at end (tea-ready))
    )
  )

  ; Both items must remain ready throughout serving, then are consumed.
  (:durative-action serve
    :parameters ()
    :duration (= ?duration 1)
    :condition (and
      (at start (robot-free))
      (at start (tea-ready))
      (at start (snack-ready))
      (over all (tea-ready))
      (over all (snack-ready))
    )
    :effect (and
      (at start (not (robot-free)))
      (at end (not (tea-ready)))
      (at end (not (snack-ready)))
      (at end (robot-free))
      (at end (served))
    )
  )
)
