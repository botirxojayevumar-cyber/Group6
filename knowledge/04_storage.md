# MySQL and Matplotlib

## Storage transactions
SQLAlchemy engine.begin opens a transaction for reading and associated events. A unique constraint on topic, run_id and sequence prevents duplicate readings. Configure a mysql+pymysql URL for MySQL. SQLite supports isolated offline tests.
Source https://docs.sqlalchemy.org/en/20/tutorial/dbapi_transactions.html

## Historical charts
Matplotlib Figure can save a PNG to a BytesIO buffer. Use the noninteractive Agg backend and serialize rendering with a lock. Filter historical readings by device and time range.
Source https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html

## Route visualization
The simulated route is drawn as longitude on the x axis and latitude on the y axis, using the stored readings of one vehicle ordered by time. The first point marks the start and the last point the latest position.
Source https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html
