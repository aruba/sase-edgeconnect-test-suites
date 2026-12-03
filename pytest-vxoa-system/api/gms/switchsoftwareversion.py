from .report import TabReport

class SwitchVersion(TabReport):
    def __init__(self):
        super(SwitchVersion, self).__init__()
        self.el = self.be.el['gms_switch_software_version']
