from .report import TabReport
from api.common.appliancerestsession import RestURL

class BannersTab(TabReport):
    """
    Load Banners tab from UI
    Author: xjiang
    """
    def __init__(self):
        super(BannersTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_banners']]
        self.el = self.be.el['gms_banners']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.BANNERS
    
    def parseRest(self, rest_dict):
        """
        rest_dict: {"motd" : "str",
                    
                    "issue" : "str"
                    }
        return: list of lists
        """
        return [[rest_dict["issue"], rest_dict["motd"]]]
