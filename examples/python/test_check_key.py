"""python3 -m unittest test_check_key.py"""
import unittest

from check_key import problems

KEY = "vid_0123456789ABCDEFGHIJKLMNOPQRSTUV"


class Problems(unittest.TestCase):
    def test_a_well_formed_key_has_no_problems(self):
        self.assertEqual(problems(KEY), [])

    def test_an_empty_key_is_named_as_empty(self):
        self.assertEqual(problems(""), ["The key is empty: nothing was typed or pasted."])

    def test_a_trailing_line_break_is_named(self):
        self.assertEqual(problems(KEY + "\n"), ["There is a space or line break before or after the key."])

    def test_the_full_stop_of_the_sentence_is_named(self):
        self.assertEqual(problems(KEY + "."), [
            "It is 37 characters long instead of 36.",
            "After vid_ there is a character that is not a letter or digit (a full stop, a quote).",
        ])

    def test_a_pasted_label_is_named(self):
        self.assertEqual(problems("Your key: " + KEY), [
            "There is a space inside the key: more than the key was pasted.",
            "It does not start with vid_.",
            "It is 46 characters long instead of 36.",
        ])

    def test_a_non_breaking_space_inside_is_named(self):
        self.assertEqual(problems(KEY[:20] + " " + KEY[20:]), [
            "There is a space inside the key: more than the key was pasted.",
            "There is a character outside plain ASCII (a non-breaking space or typographic quote from an e-mail).",
            "It is 37 characters long instead of 36.",
        ])

    def test_a_cut_off_key_is_too_short(self):
        self.assertEqual(problems(KEY[:30]), ["It is 30 characters long instead of 36."])


if __name__ == "__main__":
    unittest.main()
