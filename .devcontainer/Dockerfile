FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# yarn repo in base image has an expired key and breaks apt-get update
RUN rm -f /etc/apt/sources.list.d/yarn.list
