from .report import TabReport

class LicenseMgmt(TabReport):
    def __init__(self):
        super(LicenseMgmt, self).__init__()
        self.el = self.be.el['gms_license_management']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_license_mgmt']]
