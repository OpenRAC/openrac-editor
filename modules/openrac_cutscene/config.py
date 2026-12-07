"""SCons asks this file whether and how to build the cutscene module."""


def can_build(env: object, platform: str) -> bool:
    """The module builds on every platform."""
    return True


def configure(env: object) -> None:
    """Nothing to set up."""
    pass


def get_doc_classes() -> list[str]:
    """The classes documented in doc_classes/."""
    return [
        "Cutscene",
        "CutsceneActor",
        "CutsceneCamera",
        "CutsceneEvent",
        "CutsceneLayer",
        "CutsceneMood",
        "CutscenePath",
        "CutsceneShake",
        "CutsceneSound",
        "CutsceneSubtitle",
    ]


def get_doc_path() -> str:
    """Where the class docs are."""
    return "doc_classes"
