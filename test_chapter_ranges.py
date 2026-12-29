import unittest

from message_match import MessageMatch


def matches(text):
	message = MessageMatch(text.lower())
	message.make_dic()
	return list(message.dic.values())


class ChapterRangeTests(unittest.TestCase):
	def test_last_and_first_verse(self):
		self.assertEqual(
			matches("John 3:36-4:1 KJV"),
			[
				["John", 3, 36, 177, "KJV"],
				["John", 4, 1, 2, "KJV"],
			],
		)

	def test_intervening_chapters_and_list(self):
		self.assertEqual(
			matches("1 John 1:9 – 3:2, 5-6; 4:1 NRSV"),
			[
				["1John", 1, 9, 177, "NRSVUE"],
				["1John", 2, 1, 177, "NRSVUE"],
				["1John", 3, 1, 3, "NRSVUE"],
				["1John", 3, 5, 7, "NRSVUE"],
				["1John", 4, 1, 2, "NRSVUE"],
			],
		)

	def test_ranges_in_a_list(self):
		self.assertEqual(
			matches("John 2:1, 24-3:2; 3:35-4:1, 5"),
			[
				["John", 2, 1, 2, ""],
				["John", 2, 24, 177, ""],
				["John", 3, 1, 3, ""],
				["John", 3, 35, 177, ""],
				["John", 4, 1, 2, ""],
				["John", 4, 5, 6, ""],
			],
		)

	def test_same_chapter(self):
		self.assertEqual(matches("John 3:16-3:18"), matches("John 3:16-18"))
		self.assertEqual(matches("John 3:16-3:16"), matches("John 3:16"))

	def test_repeated_range_and_another_book(self):
		self.assertEqual(
			matches("Gen 21:1-22:21, 21:1-22:21, Job 1"),
			[
				["Gen", 21, 1, 177, ""],
				["Gen", 22, 1, 22, ""],
				["Job", 1, 1, 177, ""],
			],
		)

	def test_different_versions_are_kept(self):
		self.assertEqual(
			matches("John 3:36-4:1 ESV, John 3:36-4:1 KJV"),
			matches("John 3:36-4:1 ESV") + matches("John 3:36-4:1 KJV"),
		)

	def test_long_range_does_not_displace_the_next_reference(self):
		result = matches("Psalm 1:2-25:3, John 3:16")
		self.assertEqual([m[1] for m in result[:-1]], list(range(1, 26)))
		self.assertEqual(result[-1], ["John", 3, 16, 17, ""])

		self.assertEqual(
			matches("Psalm 1-30, John 3:16-4:2"),
			matches("Psalm 1-30") + matches("John 3:16-4:2"),
		)

	def test_invalid_ranges_do_not_prevent_other_matches(self):
		for invalid in (
			"John 4:2-3:16",
			"John 3:18-3:16",
			"John 3:0-4:2",
			"John 3:16-4:0",
			"John 3:16--4:2",
			"Jude 1:8-2:2",
			"Psalm 1-2-3",
			"Hebrews Chapter 2-4-6",
			"Psalm 1:2-999:3",
			"Psalm 1:999-2:1",
		):
			with self.subTest(invalid=invalid):
				self.assertEqual(
					matches(invalid + "; Mark 1:2"),
					[
						["Mark", 1, 2, 3, ""],
					],
				)

	def test_worded_range(self):
		self.assertEqual(
			matches("John chapter 3 verse 36 to chapter 4 verse 2 NIV"),
			matches("John 3:36-4:2 NIV"),
		)

		words = "John chapter 3 verse 36 to chapter 4 verse 2"
		self.assertEqual(matches(words), matches("John 3:36 to 4:2"))
		self.assertEqual(matches(words), matches("John chapter 3 verse 36-4:2"))
		self.assertEqual(matches(words + " - notes"), matches("John 3:36-4:2"))
		self.assertEqual(
			matches(words + "; 1 Peter 1:3"),
			matches("John 3:36-4:2") + matches("1 Peter 1:3"),
		)

	def test_prose_after_a_dash(self):
		for text in ("John 3:16 - what it means.", "John 3:16 – More text."):
			self.assertEqual(matches(text), matches("John 3:16"))
		self.assertEqual(
			matches("John 3:35-4:2 – notes."), matches("John 3:35-4:2")
		)

	def test_following_books(self):
		self.assertEqual(
			matches("John 3:16-4:2; 1 Peter 1:3 and Genesis 2:1"),
			[
				["John", 3, 16, 177, ""],
				["John", 4, 1, 3, ""],
				["1Pet", 1, 3, 4, ""],
				["Gen", 2, 1, 2, ""],
			],
		)

		for book in ("1 Peter", "1Pet", "2 John", "2John"):
			for separator in (" ", ", ", "; ", ",", ";", "\n"):
				other = f"{book} 1:3"
				with self.subTest(book=book, separator=separator):
					self.assertEqual(
						matches("John 3:16-4:2" + separator + other),
						matches("John 3:16-4:2") + matches(other),
					)

		self.assertEqual(
			matches("John 3:16, 2 NIV 1 John 1:9"),
			matches("John 3:16, 2 NIV") + matches("1 John 1:9"),
		)

	def test_first_mention_wins(self):
		self.assertEqual(
			matches("John 2, John 1:1-3:3"),
			[
				["John", 2, 1, 177, ""],
				["John", 1, 1, 177, ""],
				["John", 3, 1, 4, ""],
			],
		)

	def test_existing_formats(self):
		self.assertEqual(
			matches("Luke 9:1-10; 12, 10:5 ESV"),
			[
				["Luke", 9, 1, 11, "ESV"],
				["Luke", 9, 12, 13, "ESV"],
				["Luke", 10, 5, 6, "ESV"],
			],
		)
		self.assertEqual(
			matches("John chapter 3 verses 16, 18–20"),
			matches("John 3:16,18-20"),
		)
		self.assertEqual(
			matches("Luke chapter 1 verse 9, John 3:35-4:2"),
			matches("Luke 1:9") + matches("John 3:35-4:2"),
		)
		self.assertEqual(
			matches("Hosea Chapters 3-4,8"),
			[
				["Hos", 3, 1, 177, ""],
				["Hos", 4, 1, 177, ""],
				["Hos", 8, 1, 177, ""],
			],
		)
