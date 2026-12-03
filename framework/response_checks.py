from decimal import Decimal


def assert_json_response(response, status=200):
    assert response.status_code == status, (response.url, response.text[:300])
    assert response.headers["Content-Type"].split(";")[0] == "application/json"
    return response.json()


def assert_required_fields(record, fields):
    assert isinstance(record, dict), record
    assert fields.keys() <= record.keys(), (fields.keys() - record.keys(), record)
    assert_field_types(record, fields)


def assert_field_types(record, fields):
    assert isinstance(record, dict), record
    for key in fields.keys() & record.keys():
        assert type(record[key]) is fields[key], (key, record[key])


def decimal_value(value):
    assert isinstance(value, str), value
    amount = Decimal(value)
    assert amount.is_finite(), value
    return amount


def assert_validation_error(response, field):
    error = assert_json_response(response, status=422)
    assert isinstance(error, dict) and field in error, error
    messages = error[field]
    assert isinstance(messages, list) and messages, error
    assert all(isinstance(message, str) and message.strip() for message in messages), error
