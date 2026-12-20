FROM debian:bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      libreoffice-impress fonts-nanum fonts-nanum-extra fonts-noto-cjk fontconfig poppler-utils \
    && rm -rf /var/lib/apt/lists/*
# Map the deck's NanumSquareOTF_ac family names onto the installed NanumSquare faces.
RUN mkdir -p /etc/fonts/conf.d && printf '%s\n' \
  '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>' \
  '<alias><family>NanumSquareOTF_ac</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquareOTF_ac Bold</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquareOTF_ac ExtraBold</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquareOTF ExtraBold</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquareOTF</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquare Bold</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '<alias><family>NanumSquare ExtraBold</family><prefer><family>NanumSquare</family></prefer></alias>' \
  '</fontconfig>' > /etc/fonts/conf.d/99-nanum-alias.conf && fc-cache -f
WORKDIR /work
