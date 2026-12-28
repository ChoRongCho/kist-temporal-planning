(define (knowledge serving-po) (:problem serving)
 (:unknown-literals (dirty r0) (dirty r1)) (:knowledge-updates (oneof (dirty r0) (and (not (dirty r0)) (done r0))) (oneof (dirty r1) (and (not (dirty r1)) (done r1)))))
