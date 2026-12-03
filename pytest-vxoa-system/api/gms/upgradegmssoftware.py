from .report import TabReport

class UpgradeGms(TabReport):
    def __init__(self):
        super(UpgradeGms, self).__init__()
        self.el = self.be.el['gms_upgrade_gms_software']
