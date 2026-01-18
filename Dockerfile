FROM alpine:latest

RUN apk add --no-cache git go build-base

WORKDIR /tools
