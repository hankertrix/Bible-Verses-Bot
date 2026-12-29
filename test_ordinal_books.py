import unittest

from message_match import MessageMatch


def parse(message):
    matches = MessageMatch(message.lower())
    matches.make_dic()
    return list(matches.dic.values())


class OrdinalBookTests(unittest.TestCase):
    def test_ordinals_match_numbered_books(self):
        for ordinal, reference in (
            ("1st", "John 1:9 NIV"),
            ("2nd", "Timothy Chapter 3 Verses 16-17 ESV"),
            ("3rd", "Jn 1:2"),
            ("4th", "Maccabees 2"),
            ("1ST", "Kings Chapters 2-3"),
            ("2nd", "Cor 3:1,3"),
        ):
            with self.subTest(ordinal=ordinal, reference=reference):
                expected = parse(f"{ordinal[0]} {reference}")
                self.assertTrue(expected)
                self.assertEqual(parse(f"{ordinal} {reference}"), expected)
                self.assertEqual(parse(f"{ordinal}{reference}"), expected)

        self.assertEqual(parse("1st Kgs 2:1"), parse("1Kgs 2:1"))

    def test_adjacent_references_and_duplicates(self):
        self.assertEqual(
            parse("/verse John 3:16, 2nd John 1:7\n2 John 1:7"),
            [["John", 3, 16, 17, ""], ["2John", 1, 7, 8, ""]],
        )

    def test_following_books_are_not_part_of_the_verse_list(self):
        for first, separator, following in (
            ("1st Timothy Chapter 3 Verse 16", "; ", "John 1:3"),
            ("1st Timothy Chapter 3 Verse 16", ", ", "2st Peter 1:3"),
            ("1st John 1:9", ";", "2 Peter 1:3"),
            ("1stJohn1:9", ",", "Luke 1:3"),
            ("2ndTimothy 3:16 NIV", " ", "2 John 1:7"),
        ):
            with self.subTest(separator=separator, following=following):
                self.assertEqual(
                    parse(first + separator + following),
                    parse(first) + parse(following),
                )

    def test_only_valid_book_numbers_are_converted(self):
        for reference in (
            "1nd Peter 1:3",
            "2st Peter 1:3",
            "3th Maccabees 1",
            "4rd Maccabees 1",
            "11st Timothy 1:3",
            "1st\nTimothy 1:3",
            "1stJohn2ndPeter1:2",
            "1stJohn1bad 1:9",
            "John 1st",
            "John 3:1st",
        ):
            with self.subTest(reference=reference):
                self.assertEqual(parse(reference), [])

        self.assertEqual(parse("On the 1st Luke 3:16"), parse("Luke 3:16"))
        self.assertEqual(
            parse("1st Timothy 3:16; 2st Peter 1:3"), parse("1 Timothy 3:16")
        )
