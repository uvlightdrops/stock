from influxdb_client import InfluxDBClient, Point, WritePrecision

class InfluxDBHandler:
    def __init__(self, url, token, org, bucket):
        self.client = InfluxDBClient(url=url, token=token, org=org)
        self.bucket = bucket

    def write_data(self, measurement, tags, fields, timestamp=None):
        """
        :param measurement: Name of the measurement
        :param tags: Dictionary of tags
        :param fields: Dictionary of fields
        :param timestamp: Optional timestamp for the data point
        """
        point = Point(measurement).tag("location", tags.get("location", "unknown"))
        for key, value in fields.items():
            point = point.field(key, value)
        if timestamp:
            point = point.time(timestamp, WritePrecision.NS)
        
        with self.client.write_api() as write_api:
            write_api.write(bucket=self.bucket, record=point)

    def query_data(self, query):
        """
        :param query: InfluxDB query string
        :return: Query results
        """
        query_api = self.client.query_api()
        result = query_api.query(query, org=self.client.org)
        return result

    def close(self):
        """Close the InfluxDB client."""
        self.client.close()
