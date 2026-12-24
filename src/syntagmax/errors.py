# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2025-03-29
# Description: Exit codes and error classes for Syntagmax.

from enum import IntEnum


class ExitCode(IntEnum):
    """Canonical numerical process exit codes for the Syntagmax CLI.

    Codes 0–2 and 130 follow POSIX / Click conventions; codes 65–78 follow a
    BSD <sysexits.h>-inspired scheme so each non-successful exit class has a
    distinct numerical exit status.
    """

    OK = 0
    VALIDATION_ERROR = 1
    USAGE_ERROR = 2
    DATA_ERROR = 65
    GIT_ERROR = 66
    EXTERNAL_TOOL_ERROR = 69
    INTERNAL_ERROR = 70
    IO_ERROR = 74
    PLUGIN_ERROR = 76
    WARNINGS_ERROR = 77
    CONFIG_ERROR = 78
    INTERRUPTED = 130


class RMSException(Exception):
    """Base exception for all Syntagmax domain and operational errors."""

    exit_code: int = int(ExitCode.VALIDATION_ERROR)


class InvalidArtifactIdentifier(RMSException):
    """Raised when an artifact identifier violates syntactic rules."""

    exit_code: int = int(ExitCode.VALIDATION_ERROR)


class UnsupportedOperation(RMSException):
    """Raised when an operation is not supported by the target driver."""

    exit_code: int = int(ExitCode.CONFIG_ERROR)


class InterruptedExecutionError(RMSException):
    """Raised when CLI execution is interrupted by SIGINT / Ctrl+C."""

    exit_code: int = int(ExitCode.INTERRUPTED)


class FatalError(RMSException):
    """Base class for fatal errors that immediately halt execution.

    Subclasses assign distinct ``ExitCode`` values while remaining
    ``FatalError`` instances for library consumers (``syntagmax.api``).
    """

    exit_code: int = int(ExitCode.CONFIG_ERROR)

    def __init__(self, errors: list[object] | str, *, exit_code: int | None = None):
        if isinstance(errors, str):
            self.errors = [errors]
        else:
            self.errors = [str(err) for err in errors]
        if exit_code is not None:
            self.exit_code = int(exit_code)
        else:
            self.exit_code = int(type(self).exit_code)
        super().__init__('\n'.join(self.errors))


class ValidationFailureError(FatalError):
    """Fatal domain, artifact, or model validation failure (exit code 1)."""

    exit_code: int = int(ExitCode.VALIDATION_ERROR)


class UsageFailureError(FatalError):
    """CLI usage or option combination error (exit code 2)."""

    exit_code: int = int(ExitCode.USAGE_ERROR)


class DataInputError(FatalError):
    """Malformed runtime input data or workspace precondition failure (exit code 65)."""

    exit_code: int = int(ExitCode.DATA_ERROR)


class GitError(FatalError):
    """Git repository, worktree, revision, or baseline tagging failure (exit code 66)."""

    exit_code: int = int(ExitCode.GIT_ERROR)


class ExternalToolError(FatalError):
    """External executable or AI agent missing, timed out, or exited non-zero (exit code 69)."""

    exit_code: int = int(ExitCode.EXTERNAL_TOOL_ERROR)


class InternalError(FatalError):
    """Internal software invariant failure or incomplete installation (exit code 70)."""

    exit_code: int = int(ExitCode.INTERNAL_ERROR)


class FileSystemError(FatalError):
    """Filesystem read/write or permission failure (exit code 74)."""

    exit_code: int = int(ExitCode.IO_ERROR)


class PluginError(FatalError):
    """Plugin discovery, loading, hook lookup, or hook contract/execution failure (exit code 76)."""

    exit_code: int = int(ExitCode.PLUGIN_ERROR)


class WarningsPromotedError(FatalError):
    """Warnings promoted to fatal error via --warnings-as-errors (exit code 77)."""

    exit_code: int = int(ExitCode.WARNINGS_ERROR)


class ConfigurationError(FatalError):
    """Configuration, metamodel, publish config, or target section/driver error (exit code 78)."""

    exit_code: int = int(ExitCode.CONFIG_ERROR)
