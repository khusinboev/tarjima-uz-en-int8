"""Local bidirectional NLLB translation. One loaded model for both languages."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APOSTROPHES = str.maketrans({"‘": "'", "’": "'", "ʻ": "'", "ʼ": "'"})
LANGS = {"uz":"uzn_Latn", "en":"eng_Latn"}


def clean_result(text, source):
    if source == "en":
        text = re.sub(r"([oOgG])['’ʻʼ](?=[a-zA-Z])", r"\1‘", text)
        text = re.sub(r"\b([Nn]echa) da\b", r"\1da", text)
    return text.strip()


def render_passage(decode, text, source, preview):
    result = decode(text, source, preview)
    if preview or not re.search(r"[.!?]\s+[A-Z]", text):
        return result
    # Keep context for pronouns. Retry short passages only when the model
    # appears to have dropped the final question altogether.
    if text.endswith("?") and "?" not in result and result.endswith("."):
        sentences = re.split(r"(?<=[.!?])(?<!\b[A-Z]\.)(?<!\bMr\.)(?<!\bDr\.)(?<!\bMrs\.)\s+(?=[A-Z])", text)
        if 2 <= len(sentences) <= 4 and all(len(s.split()) >= 2 for s in sentences):
            question = decode(sentences[-1], source, False)
            if question.endswith("?"):
                prefix = decode(" ".join(sentences[:-1]), source, False)
                if prefix:
                    result = prefix + " " + question
    # The sentence model sometimes misses the space or capital after a stop.
    result = re.sub(r"(?<=[a-z][a-z][.!?])(?=[A-Z][a-z]+\b)", " ", result)
    return re.sub(r"(?<=[a-z][a-z][.!?])\s+([a-z])(?=[a-z'’‘\s]|$)",
                  lambda m: " " + m[1].upper(), result)


def load(beam=None, normalize=True, directory=None, passages=True):
    import ctranslate2
    import sentencepiece

    tokenizer = sentencepiece.SentencePieceProcessor(
        model_file=str(ROOT / "model" / "sentencepiece.bpe.model"))
    model = ctranslate2.Translator(str(directory or ROOT / "translation_latin"),
                                  device="cpu", compute_type="int8", intra_threads=4)

    def decode(text, source="uz", preview=False):
        if source not in LANGS:
            raise ValueError("Unknown language.")
        if normalize:
            text = text.translate(APOSTROPHES)
        pieces = tokenizer.encode(text, out_type=str)
        if len(pieces) > 254:
            raise ValueError("Matnni qisqaroq bo‘laklarga ajrating.")
        target = LANGS["en" if source == "uz" else "uz"]
        width = beam or (2 if source == "en" and not preview else 1)
        result = model.translate_batch(
            [[LANGS[source], *pieces, "</s>"]], target_prefix=[[target]],
            beam_size=width, max_input_length=0, max_decoding_length=256)
        out = result[0].hypotheses[0]
        if not out or out[0] != target or len(out) >= 256:
            raise ValueError("Tarjima juda uzun. Matnni qisqartiring.")
        return clean_result(tokenizer.decode([t for t in out[1:] if t != "<unk>"]), source)
    if not passages:
        return decode

    def translate(text, source="uz", preview=False):
        return render_passage(decode, text, source, preview)
    return translate
