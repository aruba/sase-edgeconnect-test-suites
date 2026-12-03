from .report import TabReport
from api.common.appliancerestsession import RestURL

class ConfDhcpServer(TabReport):
    """
    Class for DHCP Server.
    """
    def __init__(self,default_view=True):
        super(ConfDhcpServer, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_dhcp_server']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_dhcp_server_configuration']
        else:
            self.el = self.be.el['gms_dhcp_server_monitoring']
