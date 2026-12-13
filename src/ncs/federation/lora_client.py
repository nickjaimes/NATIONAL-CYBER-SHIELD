"""Client-side LoRA adapter fine-tuning + SMPC submission."""
from __future__ import annotations
import numpy as np
from ncs.federation.smpc import SecureAggregator, encode_vector

try:
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer
    HAS_PEFT = True
except ImportError:
    HAS_PEFT = False


class LoRAFederatedClient:
    """Each agency fine-tunes LoRA adapters locally; only adapter deltas are shared."""

    def __init__(self, client_id: str, n_clients: int,
                 base_model: str = "meta-llama/Llama-3.1-8B",
                 epsilon: float = 0.8,
                 aggregator: SecureAggregator | None = None):
        self.client_id = client_id
        self.epsilon = epsilon
        # V4 cure (declared, Dec 13, 2026): optional shared aggregator. As
        # pasted, every client built its own private SecureAggregator while
        # callers aggregated from a separate one that never received shares,
        # so federation rounds always came back empty. Default behaviour is
        # unchanged when no shared aggregator is passed.
        self.aggregator = aggregator or SecureAggregator(n_clients, epsilon=epsilon)
        self.base_model_name = base_model
        self.model = None
        if HAS_PEFT:
            self._init_peft()

    def _init_peft(self):
        cfg = LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"],
                         lora_dropout=0.05, bias="none", task_type="CAUSAL_LM")
        base = AutoModelForCausalLM.from_pretrained(self.base_model_name,
                                                    load_in_8bit=True)
        self.model = get_peft_model(base, cfg)

    def _flatten_lora_weights(self) -> np.ndarray:
        if self.model is None:
            return np.zeros(64)
        vec = []
        for name, p in self.model.named_parameters():
            if "lora" in name:
                vec.append(p.detach().float().cpu().numpy().ravel())
        return np.concatenate(vec) if vec else np.zeros(64)

    def _apply_lora_weights(self, flat: np.ndarray):
        if self.model is None:
            return
        offset = 0
        for name, p in self.model.named_parameters():
            if "lora" in name:
                n = p.numel()
                p.data.copy_(__import__("torch").from_numpy(
                    flat[offset:offset + n].reshape(p.shape)).to(p.dtype))
                offset += n

    def local_train(self, texts: list[str], steps: int = 10):
        if not HAS_PEFT:
            return
        import torch
        tok = AutoTokenizer.from_pretrained(self.base_model_name)
        tok.pad_token = tok.eos_token
        opt = torch.optim.AdamW(self.model.parameters(), lr=1e-4)
        for _ in range(steps):
            batch = tok(texts, return_tensors="pt", padding=True, truncation=True)
            loss = self.model(**batch, labels=batch["input_ids"]).loss
            loss.backward(); opt.step(); opt.zero_grad()

    def submit_update(self):
        flat = self._flatten_lora_weights()
        noisy = flat + np.random.laplace(0, 1.0 / self.epsilon, flat.shape)
        self.aggregator.submit_shares(self.client_id, encode_vector(noisy.tolist()))

    def receive_global(self, flat: list[float]):
        self._apply_lora_weights(np.array(flat))
