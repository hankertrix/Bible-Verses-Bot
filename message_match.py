# Module containing the MessageMatch class

import re
from typing import List

import regexes
from bible_books import bible_chapt_dict, bible_dict, one_chapt_books
from bible_versions import bible_version_set, version_map

# Psalm 119 has the most verses. VerseMatch trims the end to the last verse found.
LAST_VERSE = 176


# Class of objects representing the initial matches found in the message
class MessageMatch:

    # Using slots so the bot runs faster and uses less memory
    __slots__ = ("msg", "matches", "matches_index", "dic")

    def __init__(self, msg: str) -> None:
        self.msg = msg
        self.matches = []
        self.matches_index = []
        self.dic = {}

    # Converts the string in the matches to integers
    def convert_to_int(self, match_list: List[str | int]) -> List[int]:
        return [int(i) for i in match_list]

    # The function to add a pipe character in front of the numbers in full chapters for easier splitting
    def add_pipe(self, match: re.Match) -> str:

        # Adds a pipe character to the front of the match and removes all the spaces
        return f"|{match.group()}".replace(" ", "")

    # Makes the match list have 3 items
    # For easier manipulation when the match is placed into a range
    def standardise(self, match_list: List[str | int]) -> List[int]:
        match_list = self.convert_to_int(match_list)
        if len(match_list) < 3:
            last_verse = match_list[1] + 1
            match_list.append(last_verse)

        else:
            last_verse = match_list[2] + 1
            match_list[2] = last_verse

        # Returns the match list
        return match_list

    # Finds the book number, like 1 John or 1 Timothy
    def find_book_num(self, book_index: int) -> str:
        bookindex = book_index-1

        # Checks if the book index is negative
        if bookindex < 0:

            # Sets the booknum to nothing
            return ""

        # If the book index is positive
        else:

            # Gets the book number
            booknum = self.msg[bookindex]

            # Checks if the character right before the book title is a newline character
            if self.msg[bookindex+1] == "\n":

                # Set the book number to nothing if the character before the book title is a newline character
                return ""

            # Checks if the book number is 1, 2 or 3 and sets the book number to the respective number
            elif booknum in "1234":
                # The 2 in "4:2 1Pet 1:3" ends the preceding reference.
                if bookindex and self.msg[bookindex - 1] in "0123456789:":
                    return ""
                return booknum

            # Checks if the "book number" is k
            elif booknum == "k":

                # Checks the k is part of the word greek or grk or gk
                if self.msg[bookindex-4:bookindex+1] == "greek" or self.msg[bookindex-2:bookindex+1] == "grk" or self.msg[bookindex-1] == "g":

                    # Returns the word "greek"
                    return "greek"

            # Checks if the "book number" is d
            elif booknum == "d":

                # Checks if d is part of the word add
                if self.msg[bookindex-2:bookindex+1] == "add":

                    # Returns the word "add"
                    return "add"

            # Checks if the "book number" is f
            elif booknum == "f":

                # Checks if f is part of the word of
                if self.msg[bookindex-1:bookindex+1] == "of":

                    # Returns the word "of"
                    return "of"

            # Checks if the "book number" is o
            elif booknum == "o":

                # Checks if o is part of the word to
                if self.msg[bookindex-1:bookindex+1] == "to":

                    # Returns the word "to"
                    return "to"

            # Checks if the prefix is "ep"
            elif self.msg[bookindex-1:bookindex+1] == "ep":
                return "ep"

            # No recognised prefix, e.g. the "d" in "and Genesis".
            return ""

    # Makes the book title the recognisable by the list of shortened bible book titles in bibleshort
    def shorten_book(self, book: str) -> str:

        # Removes the ( bracket
        book = book.replace("(", "").strip()

        # For Philippians, Philemon, Prayer of Azariah, Letter of Jeremiah, Greek Esther and Prayer of Manasseh
        book_title = book[:5]

        # For Judges and all the books with numbers in front of them (e.g. 1 John, 2 Chronicles and 1 Esdras)
        if book_title not in bible_dict:
            book_title = book[:4]

            # For the rest of the books
            if book_title not in bible_dict:
                book_title = book[:3]

        # Returns the book title
        return book_title.strip()

    # Finds the title of the book
    def find_book_title(self, match_index: int) -> str:
        msg = self.msg
        index = match_index
        book_index = 0

        # Iterating backwards from the previously matched start index
        while index > 0:
            index -= 1

            try:

                # If the current index isn't one less than the match index, finds a space and returns the bookindex
                if msg[index].isspace() and index != match_index - 1:
                    break

                # A new book can start immediately after a list separator.
                elif msg[index] in ",;":
                    index += 1
                    break

                elif msg[index] in "!@#$%^&*_-+={}[]?<>":
                    break

            # To handle an index error (no idea how it happens but it happens)
            except IndexError:
                break

        # In the case of no spaces before the words
        book_index = index

        # Gets the book number
        book_num = self.find_book_num(book_index)

        # Assigns the book title to the book attribute
        book = self.shorten_book(msg[index:match_index])

        # Makes the full book title
        full_book_title = f"{book_num} {book}"

        # Returns the book title
        return full_book_title.strip()

    # Combines the standardisation, the insertion of the book title and adding to the list into object lists into one single function
    def add_to_lists(
        self,
        book_code: str,
        match_index: int,
        match_list: List[str | int],
        bible_version: str,
        offset: int = 0,
    ) -> None:

        # Converts all the numbers in the list to integers and standardises the list
        match_list = self.standardise(match_list)

        # Insert the book title into the match list
        match_list.insert(0, book_code)

        # Appends the version to the back of the list
        match_list.append(bible_version)

        # A long range can have more chapters than characters in the reference.
        # Sort within the match without using up the next reference's position.
        self.matches_index.append((match_index, offset))

        # Appends the match list to the list of matches
        self.matches.append(match_list)

    # Function to search the match for the bible version
    def search_version(self, match: str) -> (str, str):

        # Use the version regex in the regexes file
        regex = regexes.bible_version_regex

        # Searches the string for the bible version
        match_obj = regex.search(match.strip())

        # Checks if the bible version is not given
        if not match_obj:

            # Returns a tuple of the match and an empty string
            return (match, "")

        # Otherwise, remove the version from the match
        match = regex.sub("", match).strip()

        # Gets the bible version
        bible_version = match_obj.group().strip().upper()

        # Gets the bible version from the version mapping
        bible_version = version_map.get(bible_version, bible_version)

        # Check if the version is in the set of accepted versions
        if bible_version in bible_version_set:

            # Returns a tuple of the match and the version
            return (match, bible_version)

        # If it's not
        else:

            # Returns a tuple of the match and an empty string
            return (match, "")

    # Convert each numeric reference into one request per chapter
    def num_converter(self, match_index: int, match: str) -> None:
        book_title = self.find_book_title(match_index)
        if book_title not in bible_dict:
            return

        book_code = bible_dict[book_title]
        match, bible_version = self.search_version(match)
        default_chapter = 0
        offset = 0

        for verse in re.split("[,;]", match):
            reference = regexes.verse_range_regex.fullmatch(verse.strip())
            if not reference:
                continue

            chapter, verse_start, end_chapter, verse_end = reference.groups()
            first_chapter = int(chapter or default_chapter)
            last_chapter = int(end_chapter or first_chapter)
            first_verse = int(verse_start)
            last_verse = int(verse_end or verse_start)

            if not first_chapter or not first_verse or not last_verse:
                continue
            if (last_chapter, last_verse) < (first_chapter, first_verse):
                continue

            # Single-chapter books cannot span chapters. Psalm 151 is the
            # highest chapter supported by the bot.
            if first_chapter != last_chapter and (
                book_code in one_chapt_books
                or last_chapter > 151
                or max(first_verse, last_verse) > LAST_VERSE
            ):
                continue

            for number in range(first_chapter, last_chapter + 1):
                start = first_verse if number == first_chapter else 1
                end = last_verse if number == last_chapter else LAST_VERSE
                self.add_to_lists(
                    book_code, match_index, [number, start, end],
                    bible_version, offset,
                )
                offset += 1

            # In 3:16-4:2,5 the last verse belongs to chapter 4.
            default_chapter = last_chapter

    # Function to iterate the chapter list and add it to the object list
    def append_chapters(self, match_index: int, book_code: str, chapter_list: List[str], bible_version: str) -> None:

        offset = 0
        for chapter in chapter_list:
            if not re.fullmatch(r"\d{1,3}(?:-\d{1,3})?", chapter):
                continue
            first, _, last = chapter.partition("-")
            for number in range(int(first), int(last or first) + 1):
                self.add_to_lists(
                    book_code, match_index, [number, 1, LAST_VERSE],
                    bible_version, offset,
                )
                offset += 1

    # Removes empty characters from the chapter list
    def remove_empty(self, chapter_list: List[str]) -> List[str]:

        # Returns the chapter list without any empty characters
        return [char for char in chapter_list if len(char.strip()) != 0]

    # The converter to convert the chapter match with the word chapter in it to a list to pass to the VerseMatch class
    def full_chapt_converter(self, match_index: int, match: str) -> None:

        # Gets the match and bible version from the search_version function
        match, bible_version = self.search_version(match)

        # Places a pipe character (|) in front of the numbers for easy splitting
        piped_match = regexes.num_portion_regex.sub(self.add_pipe, match)

        # Splits the match at the pipe character
        match_list = piped_match.split("|")

        # The front portion of the match
        front_part = match_list[0]

        # Makes a list from the front part
        front_list = front_part.split()

        # Tries to remove the word "chapter" from the list
        if "chapter" in front_list:
            front_list.remove("chapter")

        # If it doesn't exist, remove the word "chapters" from the list
        elif "chapters" in front_list:
            front_list.remove("chapters")

        # The book of the bible mentioned
        book_title = " ".join(front_list).strip()

        # Checks if the book title is not inside the dictionary
        if book_title not in bible_chapt_dict:

            # Stops further execution if it's not
            return

        # The book code that is going to be used to search the bible verses
        book_code = bible_chapt_dict[book_title]

        # Gets the chapter number portion and replace all the semicolons
        # with a comma
        chapter_number_portion = match_list[1].replace(";", ",")

        # Splits the chapter number portion into a list using commas
        chapter_list = self.remove_empty(chapter_number_portion.split(","))

        # Adds the chapters to the object list
        self.append_chapters(match_index, book_code, chapter_list, bible_version)

    # The converter to convert the chapter match without the word chapter in it to a list to be passed to the VerseMatch class
    def full_num_converter(self, match_index: int, match: str) -> None:

        # Gets the match and bible version from the search_version function
        match, bible_version = self.search_version(match)

        # Places a pipe character (|) in front of the numbers for easy splitting
        piped_match = regexes.num_portion_regex.sub(self.add_pipe, match)

        # Gets the book number
        book_num = self.find_book_num(match_index)

        # Splits the piped match using the pipe character
        match_list = piped_match.split("|")

        # Gets the book title from the book number and the front part of the match
        book_title = f"{book_num} {match_list[0]}".strip()

        # Checks if the book title is not in the list of accepted bible books
        if book_title not in bible_chapt_dict:

            # Stops any further execution
            return

        # Gets the book code to pass to the VerseMatch class
        book_code = bible_chapt_dict[book_title]

        # Gets the chapter number portion and replace all the semicolons
        # with a comma
        chapter_number_portion = match_list[1].replace(";", ",")

        # Splits the chapter number portion of the match using commas
        chapter_list = self.remove_empty(chapter_number_portion.split(","))

        # Makes the current index variable so the matches can be sorted
        self.append_chapters(match_index, book_code, chapter_list, bible_version)

    # The reading phase of the previous version of the bot is now fully contained in this function
    # Converter function that decides what to do with the different types of matches and pass them to their respective converters
    def converter(self, match_index: int, match: str) -> None:

        # Convert "chapter 3 verse 36 to chapter 4 verse 2" to "3:36-4:2"
        # so both formats use the same range and list handling.
        if match.startswith("chapter "):
            match = re.sub(r"chapter (\d+) verses? ", r"\1:", match)

        if ":" in match:
            match = re.sub(r" +to +(?=\d)", "-", match)
            self.num_converter(match_index, match)

        # For bible chapters that are in the format John Chapter 3
        elif "chapter" in match:
            self.full_chapt_converter(match_index, match)

        # For bible chapters that are in the format John 3
        else:
            self.full_num_converter(match_index-1, match)

    # Finds the number portion of the bible verse and passes the match and the match index to the converter function
    def find_num(self) -> None:
        text = self.msg
        num_regex = regexes.number_regex
        self.matches.clear()
        self.matches_index.clear()
        for match in num_regex.finditer(text):
            self.converter(match.start(), match.group())

    # Finds the chapter ... verse ... portion of the bible verse and passes the match and the match index to the converter function
    def find_chapt(self) -> None:
        text = self.msg
        chapt_regex = regexes.chapter_regex
        for match in chapt_regex.finditer(text):
            self.converter(match.start(), match.group())

    # Finds the chapters mentioned without the word chapter and passes the match and the match index to the converter function
    def find_full_num(self) -> None:
        text = self.msg
        full_num_regex = regexes.full_chapter_num_regex
        for match in full_num_regex.finditer(text):
            self.converter(match.start(), match.group())

    # Finds the chapters mentioned with the word chapter and passes the match and the match index to the converter function
    def find_full_chapt(self) -> None:
        text = self.msg
        full_chapt_regex = regexes.full_chapter_chapt_regex
        for match in full_chapt_regex.finditer(text):
            self.converter(match.start(), match.group())

    # A function to call all the 4 find functions above
    def find_all(self) -> None:
        self.find_num()
        self.find_chapt()
        self.find_full_chapt()
        self.find_full_num()

    # Makes a dictionary of matches sorted by the match index
    def make_dic(self) -> None:

        # For measuring performance
        # start_time = time.perf_counter()

        self.find_all()
        self.dic = {}

        # Keep the first mention, even if a whole chapter was matched after
        # an identical chapter inside a verse range.
        seen = set()
        matches = zip(self.matches_index, self.matches)
        for position, match in sorted(matches, key=lambda item: item[0]):
            key = tuple(match)
            if position in self.dic or key in seen:
                continue
            self.dic[position] = match
            seen.add(key)

        # For measuring performance
        # logging.debug(f"MessageMatch time taken: {time.perf_counter() - start_time}")
