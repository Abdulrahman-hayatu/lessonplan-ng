# Stage 3: LoRA fine-tune

## Data (distillation, filtered by the judge)

1. Write new training requests: different topics from the eval set. **No topic in
   the eval set's test split may appear in training data.** Check this with a
   script, not by eye, and commit the check.
2. Generate plans for them with the strongest API model.
3. Keep only plans that pass every deterministic check and score at least 4 on
   every criterion the judge is trusted for (from stage 2). Report how many survive.
4. Target 1,500-3,000 kept examples. Store them on the Hugging Face Hub as a
   dataset with a card that explains the filtering.

## Training

- Base model: a 3B instruct model (e.g. Qwen2.5-3B-Instruct or Llama-3.2-3B-Instruct;
  check each licence before publishing a derivative).
- LoRA with PEFT (or Unsloth for speed) on a free Kaggle or Colab GPU.
- Train on the chat format the generator uses (system prompt + user prompt →
  plan JSON), so the fine-tune is a drop-in replacement in `configs/models.yaml`.
- Track runs in MLflow (you already use it on DagsHub). Pick the checkpoint on
  the dev split; evaluate on test once.

## Report

- Base 3B vs fine-tuned 3B vs 70B API, on the test split.
- Valid-JSON rate is a headline metric: small models often fail here first.
- Cost: GPU price per hour divided by measured plans per hour.
