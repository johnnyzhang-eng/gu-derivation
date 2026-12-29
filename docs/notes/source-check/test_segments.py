"""Small artificial editions exercise the boundary cases without access to either book."""
import unittest

from segments import split


def index(*pairs):
    locations, chapters, external = {}, {}, []
    for n, (source, base) in enumerate(pairs, 1):
        key = ("1", str(n), str(n))
        chapters[key] = ["title", *base]
        for i, line in enumerate(["title", *source], 1):
            external.append(line)
            same = i <= len(chapters[key]) and line == chapters[key][i - 1] and bool(line)
            locations[len(external)] = (key, i, same)
    return locations, chapters, external


class TestSegments(unittest.TestCase):
    def test_ends_on_title(self):
        data = index((["x"], ["x"]), (["y"], ["y"]))
        self.assertEqual([(i, j, label) for i, j, *_, label, lo, hi, left, right in split(data, 2, 3)],
                         [(2, 2, "同位"), (3, 3, "章题")])
        self.assertEqual(list(split(data, 3, 3))[0][5:8], ["章题", 1, 1])

    def test_inserted_subheading(self):
        data = index((["a", "b"], ["heading", "a", "b"]))
        self.assertEqual(list(split(data, 1, 3))[1][5:8], ["移位", 3, 4])

    def test_repeated_line_is_not_a_unique_match(self):
        data = index((["e", "x", "f"], ["e", "new", "x", "x", "f"]))
        self.assertEqual(list(split(data, 3, 3))[0][5:], ["相邻候选", 3, 5, "2/2", "4/6"])

    def test_changed_neighbor_widens_range(self):
        data = index((["a", "b", "c", "d"], ["a", "bc", "d"]))
        self.assertEqual(list(split(data, 4, 4))[0][5:], ["扩大候选", 3, 3, "2/2", "5/4"])

    def test_no_body_between_anchors(self):
        data = index((["a", "b", "c"], ["a", "c"]))
        self.assertEqual(list(split(data, 3, 3))[0][5:8], ["边界冲突", "", ""])

    def test_whole_chapter_is_only_a_candidate(self):
        data = index((["x"], ["y"]))
        self.assertEqual(list(split(data, 2, 2))[0][5:8], ["全章候选", 2, 2])

    def test_gap_between_chapters_is_an_error(self):
        data = index((["a"], ["a"]), (["b"], ["b"]))
        del data[0][3]
        with self.assertRaises(ValueError):
            list(split(data, 2, 4))


if __name__ == "__main__":
    unittest.main()
