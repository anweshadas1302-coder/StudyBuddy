import json
from pathlib import Path


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": s.strip("\n").splitlines(True)}


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s.strip("\n").splitlines(True)}


cells = [
md(r"""
# StudyBuddy QLoRA fine-tune (Llama-3.2-1B-Instruct)
1. Runtime > Change runtime type > **T4 GPU**
2. Run the cells in order. When asked, upload `train.jsonl`, `val.jsonl`, `test.jsonl`
3. At the end it downloads `adapter.zip`, `tuned_answers.json`, `base_answers.json`
"""),
code(r"""
!pip install -q -U peft bitsandbytes accelerate datasets
"""),
code(r"""
import torch
assert torch.cuda.is_available(), "Turn on a GPU: Runtime > Change runtime type > T4 GPU"
from google.colab import files
up = files.upload()   # select train.jsonl, val.jsonl, test.jsonl
"""),
code(r"""
import json
from datasets import Dataset

BASE = "unsloth/Llama-3.2-1B-Instruct"   # ungated mirror of meta-llama/Llama-3.2-1B-Instruct
SYSTEM = "You are StudyBuddy, a concise study assistant. Answer the question accurately in 1-3 sentences."

def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

train, val, test = load("train.jsonl"), load("val.jsonl"), load("test.jsonl")
print(len(train), len(val), len(test))
"""),
code(r"""
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

tok = AutoTokenizer.from_pretrained(BASE)
tok.pad_token = tok.eos_token
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
model = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=bnb, device_map="auto")
"""),
code(r"""
def encode(ex):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": ex["question"]}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    full = prompt + ex["answer"] + "<|eot_id|>"
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    f = tok(full, add_special_tokens=False, truncation=True, max_length=512)["input_ids"]
    labels = ([-100] * len(p) + f[len(p):])[:len(f)]   # train on the answer only
    return {"input_ids": f, "attention_mask": [1] * len(f), "labels": labels}

ds_train = Dataset.from_list(train).map(encode, remove_columns=list(train[0].keys()))
ds_val = Dataset.from_list(val).map(encode, remove_columns=list(val[0].keys()))
print(ds_train)
"""),
code(r"""
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

model = prepare_model_for_kbit_training(model)
cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                 target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
model = get_peft_model(model, cfg)
model.print_trainable_parameters()
"""),
code(r"""
from transformers import TrainingArguments, Trainer, DataCollatorForSeq2Seq

args = TrainingArguments(
    output_dir="out", num_train_epochs=3, per_device_train_batch_size=4,
    gradient_accumulation_steps=4, learning_rate=2e-4, lr_scheduler_type="cosine",
    warmup_ratio=0.05, logging_steps=5, eval_strategy="epoch", save_strategy="no",
    fp16=True, optim="paged_adamw_8bit", report_to="none")
trainer = Trainer(model=model, args=args, train_dataset=ds_train, eval_dataset=ds_val,
                  data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
model.config.use_cache = False
trainer.train()
"""),
code(r"""
model.save_pretrained("adapter")
tok.save_pretrained("adapter")
model.config.use_cache = True
model.eval()

def answer(q):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    enc = tok(text, add_special_tokens=False, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=160, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0][enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()

from tqdm.auto import tqdm

def run_all(tag):
    rows = [{"question": ex["question"], "reference": ex["answer"], "answer": answer(ex["question"])}
            for ex in tqdm(test)]
    json.dump(rows, open(f"{tag}_answers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rows

tuned = run_all("tuned")
with model.disable_adapter():      # same 4-bit model, adapter switched off = fair baseline
    base = run_all("base")
print(tuned[0]["question"], "\nTUNED:", tuned[0]["answer"], "\nBASE:", base[0]["answer"])
"""),
code(r"""
import shutil
shutil.make_archive("adapter", "zip", "adapter")
for f in ["tuned_answers.json", "base_answers.json", "adapter.zip"]:
    files.download(f)
"""),
]

nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                   "kernelspec": {"display_name": "Python 3", "name": "python3"}}}
out = Path(__file__).parent / "studybuddy_qlora.ipynb"
out.write_text(json.dumps(nb, indent=1), encoding="utf-8")
print("Wrote", out)
