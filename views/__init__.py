"""
Views package
"""
from .theme_manager          import ThemeManager
from .dashboard_view         import DashboardView
from .register_machine_view  import RegisterMachineView
from .register_operator_view import RegisterOperatorView
from .alarm_view             import AlarmView
from .communication_view     import CommunicationView

__all__ = [
    "ThemeManager",
    "DashboardView",
    "RegisterMachineView",
    "RegisterOperatorView",
    "AlarmView",
    "CommunicationView",
]