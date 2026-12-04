import logging


def setup_logger(log_file="pipeline.log"):
    """Log to both the console and a file."""
    root = logging.getLogger()
    if root.handlers:  # avoid duplicate handlers if called twice
        return
    root.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    for handler in (logging.FileHandler(log_file), logging.StreamHandler()):
        handler.setFormatter(formatter)
        root.addHandler(handler)
