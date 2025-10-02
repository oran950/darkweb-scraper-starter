FROM alpine:3.20
RUN apk add --no-cache tor curl netcat-openbsd
COPY torrc /etc/tor/torrc
EXPOSE 9050
CMD ["tor","-f","/etc/tor/torrc"]
