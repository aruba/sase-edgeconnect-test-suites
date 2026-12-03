from .report import TabReport
from api.common.appliancerestsession import RestURL

class WccpTab(TabReport):
    """
    Load wccp tab from UI
    """
    def __init__(self):
        super(WccpTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_wccp']]
        self.el = self.be.el['gms_wccp_tab']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.WCCP

    def parseRest(self, rest):
        results = []
        for groupId in list(rest.keys()):
            results.append([str(groupId), 'unknown', rest[groupId]["admin"], rest[groupId]["router"]['1']['ipaddr'], rest[groupId]["protocol"],rest[groupId]["interface"], rest[groupId]["compatibility"], rest[groupId]["assign_method"]])
        return results