class DevSecOpsError(Exception):
    pass


class ScannerError(DevSecOpsError):
    pass


class VaultError(DevSecOpsError):
    pass


class ConfigError(DevSecOpsError):
    pass


class ReportError(DevSecOpsError):
    pass


class RemediationError(DevSecOpsError):
    pass
