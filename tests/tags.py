"""Attach a requirement id to a unittest method name."""


def publish(cls, req: str, fn):
    """Register ``fn`` on ``cls`` as ``test_[REQ-...]_...``."""
    name = f"test_[{req}]_{fn.__name__}"
    fn.__name__ = name
    fn.__qualname__ = f"{cls.__name__}.{name}"
    setattr(cls, name, fn)
