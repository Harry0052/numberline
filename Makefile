.PHONY: demo verify
demo:
	./scripts/build_site.sh
	python3 -m http.server 8000 --bind 127.0.0.1 --directory target/site

verify:
	./mvnw -B -ntp verify
	NUMBERLINE_JAR=target/numberline-0.1.0.jar ./scripts/build_site.sh
	node --test web-tests/*.test.mjs
