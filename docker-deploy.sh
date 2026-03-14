#!/bin/bash

REPO=7secondsolar
APP=autopv_reports
TAG=2024.1.pre.5.7

DOCKER_IMAGE_NAME=$REPO/$APP:$TAG

docker build --no-cache --platform linux/amd64 -t $DOCKER_IMAGE_NAME .
docker push $DOCKER_IMAGE_NAME
