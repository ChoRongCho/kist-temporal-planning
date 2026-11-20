FROM python:3.10-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    LANG=C.UTF-8

# Current Python planners need no additional Debian packages.
# Avoid making the runtime build depend on APT mirror connectivity.

WORKDIR /opt/project-dependencies
COPY requirements.txt ./requirements.txt
COPY code/reference/00_changmin/requirements.txt ./code/reference/00_changmin/requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt

ARG HOST_UID=1000
ARG HOST_GID=1000
RUN groupadd --non-unique --gid "$HOST_GID" KIST-temporalPlanning \
    && useradd --non-unique --uid "$HOST_UID" --gid "$HOST_GID" \
        --create-home --no-log-init --shell /bin/bash KIST-temporalPlanning

RUN printf '%s\n' \
        'PS1="\u@\h:\w\$ "' \
        'unset LS_COLORS' \
        'alias ls="ls --color=never"' \
        'alias grep="grep --color=never"' \
        'alias fgrep="fgrep --color=never"' \
        'alias egrep="egrep --color=never"' \
        >> /home/KIST-temporalPlanning/.bashrc

ENV HOME=/home/KIST-temporalPlanning \
    NO_COLOR=1 \
    CLICOLOR=0
WORKDIR /workspace
USER KIST-temporalPlanning
CMD ["bash"]
