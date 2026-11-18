from polymorph.core import word_count, split_sentences, extractive_summary

def test_word_count():
    assert word_count("One two three") == 3

def test_split_sentences():
    assert len(split_sentences("First sentence. Second sentence!")) == 2

def test_summary_nonempty():
    assert extractive_summary("First sentence. Second sentence. Third sentence.", 20)
