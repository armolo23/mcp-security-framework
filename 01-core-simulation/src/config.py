from dataclasses import dataclass

@dataclass
class LabConfig:
    base_dir: str = "lab"
    logs_dir: str = "logs"
    vulnerable_mode: bool = False
    require_confirmation: bool = True
