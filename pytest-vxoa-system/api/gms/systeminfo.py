from .report import TabReport

class ApplianceTab(TabReport):
    """
    Load appliance tab from UI
    """
    def __init__(self):
        super(ApplianceTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_system_info']]
        self.el = self.be.el['gms_system_information']
        self.tb(index=self.el['table appliance_name'])
