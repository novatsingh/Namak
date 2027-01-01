.PHONY: test full-test test-apps
test:
	python3 tests/smoke.py
	python3 tests/test20.py
	python3 tests/test21.py
	python3 tests/test22.py
	python3 tests/test23.py
	python3 tests/test24.py
	python3 tests/test25.py
	python3 tests/test26.py
	python3 tests/test27.py
	python3 tests/test28.py
	python3 tests/test29.py
	python3 tests/test30.py
	python3 tests/test31.py
	python3 tests/test32.py
	python3 tests/test33.py
	python3 tests/test34.py
	python3 tests/test35.py
	python3 tests/test36.py
	python3 tests/test37.py
	python3 tests/test_header.py
	python3 tests/test39.py
	python3 tests/test40.py
	python3 tests/test41.py
full-test: test test-apps
	python3 tests/tests.py
	python3 tests/test17.py
	python3 tests/test18.py
	python3 tests/test19.py

test-apps:
	python3 apps/tests/run.py
