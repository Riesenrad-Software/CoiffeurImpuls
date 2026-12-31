.PHONY: test

test:
	python manage.py test --settings=config.settings.test

.PHONY: runserver

runserver:
	python manage.py runserver --settings=config.settings.dev