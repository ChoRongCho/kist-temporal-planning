(define (knowledge serving-po) (:problem serving)
 (:unknown-literals (dirty r0)) (:knowledge-updates (oneof (dirty r0) (and (not (dirty r0)) (done r0)))))
