import re
from collections import Counter
import string 
import nltk
from nltk.corpus import words,brown

class ProSpellChecker:
    def __init__(self):
        self.words = None
        self.word_count = None

    def train_with_NLTK(self):
        ###下载nltk
        ###nltk.download('words');nltk.download('brown')
        # 方法1：使用NLTK的标准英语词典（23万+单词）
        english_words = set(words.words())
        # 方法2：使用布朗语料库的真实词频（更准确）
        word_freq = Counter(brown.words())
        self.word_count = {word.lower(): count for word,count in word_freq.items()
                           if word.isalpha() and word.lower in english_words}
        self.words = set(self.word_count.keys())
        self.N = sum(self.word_count.values())

    def train_with_custom_corpus(self, file_path):
        """从专业语料库文件训练"""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()

        words = re.findall(r'\b[a-z]+\b', text.lower())
        self.word_count = Counter(words)
        self.words = set(self.word_count.keys())
        self.N = sum(self.word_count.values())

    def P(self, word):
        return self.word_count.get(word, 0) / self.N if self.N > 0 else 0
    
    def correction(self, word):
        """返回最可能的纠正结果"""
        candidates = self.candidates(word)
        ###按照candidates中每个词的P选择最大的
        return max(candidates, key=self.P) if candidates else word
    
    def candidates(self, word):
        """生成所有可能的候选纠正"""
        # 按优先级返回候选词
        return (self.known([word]) or 
                self.known(self.edits1(word)) or 
                self.known(self.edits2(word)) or 
                [word])
    

    def known(self, words):
        """生成所有可能的候选纠正"""
        # 按优先级返回候选词
        return set(w for w in words if w in self.words)
    
    def edits1(self, word):
        ###生成编辑距离为1的变体
        letters = string.ascii_lowercase
        splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
        deletes = [L + R[1:] for L, R in splits if R]
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R)>1]
        replaces = [L + c + R[1:] for L, R in splits for c in letters]
        inserts = [L + c + R for L, R in splits for c in letters]
        return set(deletes + transposes + replaces + inserts)
    
    def edits2(self, word):
        ###生成编辑距离为2的变体
        return set(e2 for e1 in self.edits1(word) for e2 in self.edits1(e1))
    
speller = ProSpellChecker()
speller.train_with_NLTK()


# 测试
test_words = ["recieve", "seperate", "definately", "acommodate"]
for word in test_words:
    print(f"{word} -> {speller.correction(word)}")
