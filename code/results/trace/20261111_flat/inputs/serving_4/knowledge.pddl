(define (knowledge serving-po) (:problem serving)
 (:unknown-literals (dirty r0) (dirty r1) (dirty r2) (dirty r3)) (:knowledge-updates (oneof (dirty r0) (and (not (dirty r0)) (done r0))) (oneof (dirty r1) (and (not (dirty r1)) (done r1))) (oneof (dirty r2) (and (not (dirty r2)) (done r2))) (oneof (dirty r3) (and (not (dirty r3)) (done r3)))))
