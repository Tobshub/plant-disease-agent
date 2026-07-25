# Phase 1: Environment Setup

## Needs

- GitHub repository
- Google Colab
- Google Drive
- `requirements-training.txt`
- `requirements-app.txt`

## Colab steps

Mount Drive:

```python
from google.colab import drive
drive.mount("/content/drive")
```

Clone the repository:

```python
!git clone https://github.com/YOUR_USERNAME/plant-disease-agent.git
%cd plant-disease-agent
```

Install training dependencies:

```python
!pip install -r requirements-training.txt
```

Check storage:

```python
!df -h /content
```

Before training, choose an L4 GPU and verify it:

```python
import torch

print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
```

For inference-only work:

```python
!pip install -r requirements-app.txt
```

## Creates

A working runtime only. No model artifact is produced.

## Handoff

The environment is used by every later phase.

## Notes

A new Colab notebook has a fresh `/content`. Re-clone the repository and restore artifacts from Drive.

If disk becomes full, save artifacts first, then use:

```text
Runtime → Disconnect and delete runtime
```
