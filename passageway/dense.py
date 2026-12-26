import numpy as np

from .corpus import verified


class Encoder:
    def __init__(self):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        ort.disable_telemetry_events()
        self.tok = Tokenizer.from_str(verified("tokenizer.json").decode()).compile()
        config = ort.SessionOptions()
        config.intra_op_num_threads = 4
        self.session = ort.InferenceSession(
            verified("model.onnx"),
            sess_options=config,
            providers=["CPUExecutionProvider"],
        )

    def count(self, text: str) -> int:
        return len(
            self.tok.encode(
                text, add_special_tokens=False, padding=None, truncation=None
            ).ids
        )

    def embed(self, strings: list[str]) -> np.ndarray:
        from tokenizers import Padding, Truncation

        order = sorted(range(len(strings)), key=lambda i: len(strings[i]))
        out = np.empty((len(strings), 384), dtype=np.float32)
        for offset in range(0, len(order), 24):
            ix = order[offset : offset + 24]
            batch = self.tok.encode_batch(
                [strings[i] for i in ix],
                padding=Padding(),
                truncation=Truncation(max_length=256),
            )
            ids = np.asarray([e.ids for e in batch], dtype=np.int64)
            mask = np.asarray([e.attention_mask for e in batch], dtype=np.int64)
            states = self.session.run(
                None,
                {
                    "input_ids": ids,
                    "attention_mask": mask,
                    "token_type_ids": np.zeros_like(ids),
                },
            )[0]
            pooled = (states * mask[:, :, None].astype(np.float32)).sum(axis=1)
            out[ix] = pooled / np.linalg.norm(pooled, axis=1, keepdims=True)
        if not np.isfinite(out).all():
            raise ValueError("invalid embedding")
        return out


def nearest(matrix: np.ndarray, q: np.ndarray, k=40, approx=False) -> dict[int, float]:
    ids = np.arange(len(matrix))
    if approx:
        # Cheap prefix projection then full-vector rerank.
        ids = np.argsort(-(matrix[:, :64] @ q[:64]), kind="stable")[: 4 * k]
        matrix = matrix[ids]
    scores = matrix @ q
    order = np.lexsort((ids, -scores))[:k]
    return {int(ids[i]): float(scores[i]) for i in order}
