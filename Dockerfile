FROM moodlehq/moodle-php-apache:8.3-bookworm

ARG MOODLE_VERSION=4.5.17
ARG MOODLE_SHA256=85a44266f01a8b3ad23dc4679682c45d1e1e4cc4817d529ebd6eaa76507934b3

RUN curl -fsSL "https://download.moodle.org/download.php/direct/stable405/moodle-${MOODLE_VERSION}.tgz" -o /tmp/moodle.tgz \
    && echo "${MOODLE_SHA256}  /tmp/moodle.tgz" | sha256sum -c - \
    && tar -xzf /tmp/moodle.tgz --strip-components=1 -C /var/www/html \
    && rm /tmp/moodle.tgz \
    && mkdir -p /var/moodledata \
    && chown -R www-data:www-data /var/www/html /var/moodledata \
    && printf 'max_input_vars=5000\nmemory_limit=256M\nupload_max_filesize=100M\npost_max_size=100M\n' > /usr/local/etc/php/conf.d/moodle.ini
