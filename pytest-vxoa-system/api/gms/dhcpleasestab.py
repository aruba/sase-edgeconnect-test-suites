from .report import TabReport

class DhcpLeasesTab(TabReport):
    """
    Load Dhcp leases tab from UI
    """
    def __init__(self):
        super(DhcpLeasesTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_dhcp_leases']]
        self.el = self.be.el['gms_dhcp_leases']
        self.tb(index=self.el['table appliance_name'])

