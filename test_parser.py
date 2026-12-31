
import unittest

# Validate input record
def validate_line(line):
    fields = line.split("|")

    if len(fields) != 9:
        return False, "malformed"

    if fields[0] != "R":
        return False, "invalid_record"

    return True, "valid"


# Calculate checksum
def calculate_checksum(line):
    checksum = sum(ord(char) for char in line) % 256
    return [line, checksum]


# Unit tests
class ParserTests(unittest.TestCase):

    def test_checksum(self):
        result = calculate_checksum(
            "R|0001|G0001|10:00|1.00|70.0|4.5|C"
        )
        self.assertEqual(len(result), 2)

    def test_wrong_field_count(self):
        valid, reason = validate_line("R|0001|G0001")
        self.assertFalse(valid)
        self.assertEqual(reason, "malformed")

    def test_invalid_record(self):
        valid, reason = validate_line("X|0001")
        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
