class MCPError(Exception):
    """
    Base exception for the MCP server.
    `retryable=True` means the operation can be safely retried.
    """
    def __init__(self, message: str, retryable: bool = False):
        super().__init__(message)
        self.retryable = retryable


class AdapterError(MCPError):
    """Raised when the exchange adapter fails."""
    pass


class InvalidSymbolError(MCPError):
    """Raised when the user passes an invalid symbol."""
    pass


class ExchangeNotSupportedError(MCPError):
    """Raised when the requested exchange is not implemented."""
    pass
