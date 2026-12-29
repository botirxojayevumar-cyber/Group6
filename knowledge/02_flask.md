# Flask and JSON APIs

## Dashboard polling
Flask routes return JSON using jsonify. Browser fetch requests can periodically update the dashboard without a page reload. Provide an independent health endpoint and show unavailable data before the first message.
Source https://flask.palletsprojects.com/en/stable/patterns/javascript/

## Thread safety
The MQTT callback thread and Flask request threads share a Monitor. Use a reentrant lock for updates and snapshots. SQLAlchemy connections are scoped to individual operations and transactions.
Source https://docs.python.org/3/library/threading.html
