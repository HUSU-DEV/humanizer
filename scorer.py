"""Local perplexity scorer using GPT-2. High perplexity = more human-like."""
import math
import re
import torch
from transformers import GPT2LMHeadModel, GPT2TokenizerFast


class LocalScorer:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance

    def _load(self):
        if self._loaded:
            return
        self.tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
        self.model = GPT2LMHeadModel.from_pretrained("gpt2")
        self.model.eval()
        self._loaded = True

    def perplexity(self, text: str) -> float:
        self._load()
        encodings = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=1024)
        input_ids = encodings.input_ids

        with torch.no_grad():
            outputs = self.model(input_ids, labels=input_ids)
            loss = outputs.loss

        return math.exp(loss.item())

    def burstiness(self, text: str) -> float:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        sentences = [s for s in sentences if len(s.split()) > 1]
        if len(sentences) < 2:
            return 0.0
        lengths = [len(s.split()) for s in sentences]
        mean = sum(lengths) / len(lengths)
        std = math.sqrt(sum((l - mean) ** 2 for l in lengths) / len(lengths))
        return std / mean if mean > 0 else 0.0

    def score(self, text: str) -> dict:
        ppl = self.perplexity(text)
        burst = self.burstiness(text)
        # Rough human-likeness: higher ppl + higher burstiness = better
        human_score = min(1.0, (ppl / 200) * 0.6 + burst * 0.4)
        return {
            "perplexity": round(ppl, 1),
            "burstiness": round(burst, 3),
            "human_score": round(human_score, 2),
        }
