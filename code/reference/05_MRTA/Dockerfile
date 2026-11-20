ARG MRTA_PLATFORM=linux/amd64
FROM --platform=${MRTA_PLATFORM} gnuoctave/octave:9.4.0@sha256:f8be6269b4783a9828cf2141a4388fd194f8f0be8a8e193c3ec388a6318be973

WORKDIR /code
ENTRYPOINT ["octave", "--no-gui", "--quiet", "--no-init-file", "--no-site-file"]
