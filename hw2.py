import pygtrie


class Homework(pygtrie.CharTrie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("Суфікс має бути рядком")

        count = 0
        for word in self.keys():
            if word.endswith(pattern):
                count += 1
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("Префікс має бути рядком")

        return self.has_subtrie(prefix)


def run_tests():
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie[word] = i

    assert trie.count_words_with_suffix("e") == 1
    assert trie.count_words_with_suffix("ion") == 1
    assert trie.count_words_with_suffix("a") == 1
    assert trie.count_words_with_suffix("at") == 1
    assert trie.count_words_with_suffix("z") == 0

    assert trie.has_prefix("app") is True
    assert trie.has_prefix("ban") is True
    assert trie.has_prefix("ca") is True
    assert trie.has_prefix("dog") is False

    print("✅ Усі тести пройдено успішно!")


if __name__ == "__main__":
    run_tests()
