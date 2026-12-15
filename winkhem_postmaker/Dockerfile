FROM alpine:3.20
RUN apk add --no-cache python3 py3-numpy py3-pillow py3-opencv ffmpeg nodejs npm bash curl libgcc libstdc++ ripgrep
ENV SHELL=/bin/bash USE_BUILTIN_RIPGREP=0
RUN npm install -g @anthropic-ai/claude-code
COPY app /app
COPY run.sh /run.sh
RUN chmod +x /run.sh
CMD ["/run.sh"]
